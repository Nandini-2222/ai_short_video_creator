
"""
Dynamic Chemical Interaction Renderer.

Animates electron transfer and sharing
using structured chemical definitions.
"""

import math
import numpy as np

from manim import (
    Text,
    Circle,
    Line,
    DashedLine,
    VGroup,
    FadeIn,
    FadeOut,
    Create,
    Transform,
    MoveAlongPath,
    CubicBezier,
    config,
    UP,
    DOWN,
    WHITE,
    BLUE,
    YELLOW,
    GREY_B,
    smooth,
)

from .registry import create_visual_object

from .chemical_interactions import (
    prepare_chemical_interaction,
)


ELECTRON_COLORS = [
    "#FACC15",
    "#60A5FA",
]


def make_text(
    content,
    font_size=24,
    color=WHITE,
    max_width=3.8,
):

    result = Text(
        str(content),
        font_size=font_size,
        color=color,
    )

    if result.width > max_width:

        result.scale_to_fit_width(
            max_width
        )

    return result


def electron_positions(
    center,
    count,
    radius=0.60,
    start_angle=0,
):

    if count == 0:
        return []

    positions = []

    for index in range(count):

        angle = (
            start_angle
            + 2 * math.pi * index / count
        )

        positions.append(
            center + np.array([
                radius * math.cos(angle),
                radius * math.sin(angle),
                0,
            ])
        )

    return positions


def create_atom_visual(
    symbol,
    center,
    count,
    color,
    start_angle=0,
):

    atom = create_visual_object(
        "atom",
        parameters={
            "symbol": symbol,
            "radius": 0.30,
        },
    )

    atom["group"].move_to(center)

    shell = Circle(
        radius=0.60,
        stroke_color=GREY_B,
        stroke_width=1.5,
        stroke_opacity=0.6,
    )

    shell.move_to(center)

    electrons = VGroup()

    for position in electron_positions(
        center,
        count,
        start_angle=start_angle,
    ):

        result = create_visual_object(
            "electron",
            parameters={
                "radius": 0.065,
                "color": color,
                "show_charge": False,
            },
        )

        result["group"].move_to(
            position
        )

        electrons.add(
            result["group"]
        )

    return {
        "atom": atom["group"],
        "shell": shell,
        "electrons": electrons,
        "group": VGroup(
            shell,
            atom["group"],
            electrons,
        ),
    }


def format_ion(symbol, charge):

    magnitude = abs(charge)

    superscripts = {
        1: "",
        2: "²",
        3: "³",
    }

    sign = "⁺" if charge > 0 else "⁻"

    return (
        symbol
        + superscripts[magnitude]
        + sign
    )


def render_chemical_interaction(
    scene,
    interaction_name,
    playback_duration=12.0,
):

    if (
        isinstance(playback_duration, bool)
        or not isinstance(
            playback_duration,
            (int, float),
        )
        or not math.isfinite(
            playback_duration
        )
        or playback_duration < 8
    ):

        raise ValueError(
            "Duration must be at least "
            "8 seconds."
        )

    prepared = prepare_chemical_interaction(
        interaction_name
    )

    definition = prepared["definition"]

    validation = prepared["validation"]

    interaction_type = definition[
        "interaction_type"
    ]

    symbols = definition["elements"]

    counts = definition[
        "initial_electrons"
    ]

    fps = float(config.frame_rate)

    total_frames = round(
        playback_duration * fps
    )

    origin = scene.renderer.time

    boundaries = [
        round(total_frames * 0.25),
        round(total_frames * 0.70),
        total_frames,
    ]

    def remaining_frames(boundary):

        elapsed = round(
            (scene.renderer.time - origin)
            * fps
        )

        return max(
            0,
            boundary - elapsed,
        )

    def finish_stage(boundary):

        frames = remaining_frames(
            boundary
        )

        if frames > 0:

            scene.wait(frames / fps)

    # ======================================
    # Persistent title and information
    # ======================================

    title = make_text(
        definition["name"],
        font_size=34,
        color=BLUE,
    ).to_edge(
        UP,
        buff=0.35,
    )

    subtitle = make_text(
        interaction_type.title()
        + " Bonding",
        font_size=25,
    ).next_to(
        title,
        DOWN,
        buff=0.20,
    )

    stage_title = make_text(
        "Individual atoms",
        color=YELLOW,
    ).next_to(
        subtitle,
        DOWN,
        buff=0.35,
    )

    footer = make_text(
        "Simplified valence electron model",
        font_size=16,
        color=GREY_B,
    ).to_edge(
        DOWN,
        buff=0.30,
    )

    info = make_text(
        f"{symbols[0]}: {counts[0]} electrons"
        f"   |   "
        f"{symbols[1]}: {counts[1]} electrons",
        font_size=21,
    ).move_to(
        DOWN * 2.35
    )

    scene.add(
        title,
        subtitle,
        stage_title,
        footer,
        info,
    )

    def change_stage(label):

        replacement = make_text(
            label,
            color=YELLOW,
        ).next_to(
            subtitle,
            DOWN,
            buff=0.35,
        )

        stage_title.become(
            replacement
        )

        print(
            "[CHEMICAL STAGE]",
            label,
        )

    def change_info(content):

        replacement = make_text(
            content,
            font_size=21,
        ).move_to(
            DOWN * 2.35
        )

        info.become(
            replacement
        )

    # ======================================
    # Stage 1: Individual atoms
    # ======================================

    centers = [
        np.array([-1.05, 0.30, 0]),
        np.array([1.05, 0.30, 0]),
    ]

    left = create_atom_visual(
        symbols[0],
        centers[0],
        counts[0],
        ELECTRON_COLORS[0],
        start_angle=0,
    )

    right = create_atom_visual(
        symbols[1],
        centers[1],
        counts[1],
        ELECTRON_COLORS[1],
        start_angle=math.pi,
    )

    change_stage("Individual atoms")

    frames = remaining_frames(
        boundaries[0]
    )

    scene.play(
        FadeIn(left["group"]),
        FadeIn(right["group"]),
        run_time=max(
            1,
            round(frames * 0.40),
        ) / fps,
    )

    finish_stage(boundaries[0])

    # ======================================
    # Stage 2: Chemical interaction
    # ======================================

    if interaction_type == "ionic":

        count = definition[
            "transfer_count"
        ]

        change_stage(
            "Electron transfer"
        )

        change_info(
            f"{count} electron(s) transferred"
        )

        acceptor_positions = (
            electron_positions(
                centers[1],
                8,
                start_angle=math.pi,
            )
        )

        # Reserve the final positions
        # for incoming electrons.

        animations = []

        for index, electron in enumerate(
            right["electrons"]
        ):

            animations.append(
                electron.animate.move_to(
                    acceptor_positions[index]
                )
            )

        frames = remaining_frames(
            boundaries[1]
        )

        rearrange_frames = max(
            1,
            round(frames * 0.15),
        )

        scene.play(
            *animations,
            run_time=rearrange_frames / fps,
        )

        transfer_animations = []

        for index in range(count):

            electron = left[
                "electrons"
            ][index]

            start = electron.get_center()

            end = acceptor_positions[
                counts[1] + index
            ]

            lift = 1.10 + index * 0.22

            path = CubicBezier(
                start,
                start + UP * lift,
                end + UP * lift,
                end,
            )

            transfer_animations.append(
                MoveAlongPath(
                    electron,
                    path,
                )
            )

        frames = remaining_frames(
            boundaries[1]
        )

        scene.play(
            *transfer_animations,
            run_time=max(
                1,
                round(frames * 0.75),
            ) / fps,
            rate_func=smooth,
        )

    else:

        pairs = definition[
            "shared_pairs"
        ]

        change_stage(
            "Electron sharing"
        )

        change_info(
            f"{pairs} shared electron pair(s)"
        )

        # Move both atomic groups closer.

        frames = remaining_frames(
            boundaries[1]
        )

        scene.play(
            left["group"].animate.shift(
                np.array([0.35, 0, 0])
            ),
            right["group"].animate.shift(
                np.array([-0.35, 0, 0])
            ),
            run_time=max(
                1,
                round(frames * 0.30),
            ) / fps,
        )

        animations = []

        # Move one electron from each atom
        # into every shared pair.

        for index in range(pairs):

            y = (
                0.30
                + (
                    index
                    - (pairs - 1) / 2
                ) * 0.24
            )

            animations.extend([

                left["electrons"][index]
                .animate.move_to(
                    np.array([
                        -0.07, y, 0
                    ])
                ),

                right["electrons"][index]
                .animate.move_to(
                    np.array([
                        0.07, y, 0
                    ])
                ),

            ])

        # Keep nonbonding electrons on
        # the outer sides of each atom.

        for side, visual in enumerate(
            [left, right]
        ):

            remaining = list(
                visual["electrons"]
            )[pairs:]

            center = visual[
                "atom"
            ].get_center()

            direction = (
                math.pi
                if side == 0
                else 0
            )

            for index, electron in enumerate(
                remaining
            ):

                offset = (
                    index
                    - (len(remaining) - 1) / 2
                ) * 0.50

                angle = direction + offset

                position = center + np.array([
                    0.60 * math.cos(angle),
                    0.60 * math.sin(angle),
                    0,
                ])

                animations.append(
                    electron.animate.move_to(
                        position
                    )
                )

        frames = remaining_frames(
            boundaries[1]
        )

        scene.play(
            *animations,
            run_time=max(
                1,
                round(frames * 0.80),
            ) / fps,
            rate_func=smooth,
        )

    finish_stage(boundaries[1])

    # ======================================
    # Stage 3: Final bonding explanation
    # ======================================

    if interaction_type == "ionic":

        change_stage(
            "Ion formation"
        )

        charges = definition[
            "final_charges"
        ]

        ion_labels = VGroup()

        for visual, symbol, charge in zip(
            [left, right],
            symbols,
            charges,
        ):

            label = make_text(
                format_ion(
                    symbol,
                    charge,
                ),
                font_size=25,
                color=YELLOW,
            )

            label.next_to(
                visual["shell"],
                DOWN,
                buff=0.25,
            )

            ion_labels.add(label)

        attraction = DashedLine(
            np.array([-0.42, 0.30, 0]),
            np.array([0.42, 0.30, 0]),
            color=YELLOW,
            stroke_width=2,
        )

        explanation = make_text(
            "Opposite charges attract",
            font_size=21,
        ).move_to(
            DOWN * 1.75
        )

        change_info(
            "Electron count conserved"
        )

        frames = remaining_frames(
            boundaries[2]
        )

        scene.play(
            FadeOut(left["shell"]),
            FadeIn(ion_labels),
            Create(attraction),
            FadeIn(explanation),
            run_time=max(
                1,
                round(frames * 0.40),
            ) / fps,
        )

    else:

        change_stage(
            "Covalent bond"
        )

        pairs = definition[
            "shared_pairs"
        ]

        bond_names = {
            1: "Single bond",
            2: "Double bond",
            3: "Triple bond",
        }

        explanation = make_text(
            bond_names[pairs],
            font_size=26,
            color=YELLOW,
        ).move_to(
            DOWN * 1.55
        )

        change_info(
            f"{pairs * 2} shared electrons"
        )

        frames = remaining_frames(
            boundaries[2]
        )

        scene.play(
            FadeIn(explanation),
            run_time=max(
                1,
                round(frames * 0.30),
            ) / fps,
        )

    finish_stage(boundaries[2])

    # ======================================
    # Render report
    # ======================================

    rendered_duration = (
        scene.renderer.time - origin
    )

    difference = (
        rendered_duration
        - playback_duration
    )

    if abs(difference) > 0.10:

        raise ValueError(
            "Chemical interaction "
            "duration mismatch."
        )

    report = {
        "status":
            "chemical_interaction_completed",
        "compound":
            definition["name"],
        "formula":
            definition["formula"],
        "interaction_type":
            interaction_type,
        "stage_count": 3,
        "rendered_duration":
            round(rendered_duration, 6),
        "duration_difference":
            round(difference, 6),
        "validation":
            validation,
        "additional_ai_calls": 0,
    }

    print(
        "\n[CHEMICAL INTERACTION REPORT]"
    )

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
