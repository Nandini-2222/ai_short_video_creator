
"""
Reusable Dynamic Molecular Animation Renderer.

Creates animated molecular structure demonstrations
using validated molecular definitions.
"""

import math
import numpy as np

from manim import (
    Text,
    VGroup,
    RoundedRectangle,
    Arc,
    FadeIn,
    FadeOut,
    Create,
    Indicate,
    config,
    UP,
    DOWN,
    WHITE,
    BLUE,
    GREEN,
    YELLOW,
    GREY_B,
    linear,
    smooth,
)

from .molecule_builder import build_molecule

from animation_engine.multi_action_render_context import (
    MultiActionRenderContext,
)

from stem_engine.action_timeline import (
    validate_action_timeline,
)

MOLECULAR_ACTION_IDS = (
    "individual_atoms",
    "arrange_atoms",
    "chemical_bonds",
    "geometry",
)


STAGE_LABELS = (
    "Individual atoms",
    "Arrange atoms",
    "Display chemical bonds",
    "Molecular geometry",
)


def make_text(
    content,
    font_size=24,
    color=WHITE,
    max_width=3.8,
):

    text = Text(
        str(content),
        font_size=font_size,
        color=color,
    )

    if text.width > max_width:

        text.scale_to_fit_width(
            max_width
        )

    return text


def format_formula(formula):

    return formula.translate(
        str.maketrans(
            "0123456789",
            "₀₁₂₃₄₅₆₇₈₉",
        )
    )


def get_bond_description(molecule):

    names = {
        1: "single",
        2: "double",
        3: "triple",
    }

    counts = {}

    for bond in molecule["bonds"].values():

        order = bond["order"]

        counts[order] = (
            counts.get(order, 0) + 1
        )

    descriptions = []

    for order, count in sorted(
        counts.items()
    ):

        suffix = (
            "bond" if count == 1
            else "bonds"
        )

        descriptions.append(
            f"{count} {names[order]} {suffix}"
        )

    return ", ".join(descriptions)


def create_geometry_indicator(molecule):

    angle = molecule[
        "bond_angle_degrees"
    ]

    if angle is None:

        return VGroup()

    atoms = molecule["atoms"]

    # Identify an atom connected to
    # exactly two neighboring atoms.

    neighbors = {
        atom_id: []
        for atom_id in atoms
    }

    for bond in molecule["bonds"].values():

        source = bond["source"]
        target = bond["target"]

        neighbors[source].append(target)
        neighbors[target].append(source)

    centers = [
        atom_id
        for atom_id, adjacent
        in neighbors.items()
        if len(adjacent) == 2
    ]

    if len(centers) != 1:

        return VGroup()

    center_id = centers[0]

    first_id, second_id = neighbors[
        center_id
    ]

    center = atoms[center_id][
        "group"
    ].get_center()

    first = atoms[first_id][
        "group"
    ].get_center()

    second = atoms[second_id][
        "group"
    ].get_center()

    v1 = first - center
    v2 = second - center

    start_angle = math.atan2(
        v1[1], v1[0]
    )

    end_angle = math.atan2(
        v2[1], v2[0]
    )

    sweep = (
        end_angle - start_angle
    ) % (2 * math.pi)

    if sweep > math.pi:

        start_angle = end_angle

        sweep = (
            2 * math.pi - sweep
        )

    # Keep the angle indicator outside
    # the central atom.

    center_radius = (
        atoms[center_id]["group"].width
        / 2
    )

    radius = center_radius + 0.16

    arc = Arc(
        radius=radius,
        start_angle=start_angle,
        angle=sweep,
        arc_center=center,
        color=YELLOW,
        stroke_width=3,
    )

    return VGroup(arc)


def render_molecule_animation(
    scene,
    molecule_name,
    playback_duration=10.0,
    action_timeline=None,
):

    sync_context = None

    if action_timeline is not None:

        validate_action_timeline(action_timeline)

        actual_ids = tuple(
            action["action_id"]
            for action in action_timeline["actions"]
        )

        if actual_ids != MOLECULAR_ACTION_IDS:
            raise ValueError("Invalid molecular action order.")

        if float(config.frame_rate) != action_timeline["fps"]:
            raise ValueError("Molecular timeline FPS mismatch.")

        playback_duration = action_timeline["animation_duration"]


    if (
        isinstance(playback_duration, bool)
        or not isinstance(
            playback_duration, (int, float)
        )
        or not math.isfinite(
            playback_duration
        )
        or playback_duration < 4
    ):

        raise ValueError(
            "Playback duration must be "
            "at least 4 seconds."
        )

    molecule = build_molecule(
        molecule_name
    )

    fps = float(config.frame_rate)

    total_frames = round(
        playback_duration * fps
    )

    origin = scene.renderer.time

    if action_timeline is not None:
        sync_context = MultiActionRenderContext(
            scene,
            action_timeline,
        )

    # ======================================
    # 1. Prepare the molecular layout
    # ======================================

    molecular_group = molecule["group"]

    max_width = (
        float(config.frame_width) * 0.72
    )

    max_height = (
        float(config.frame_height) * 0.32
    )

    if molecular_group.width > max_width:

        molecular_group.scale_to_fit_width(
            max_width
        )

    if molecular_group.height > max_height:

        molecular_group.scale_to_fit_height(
            max_height
        )

    molecular_group.move_to(
        UP * 0.25
    )

    atom_group = molecule["atom_group"]
    bond_group = molecule["bond_group"]

    final_positions = [
        atom.get_center().copy()
        for atom in atom_group
    ]

    geometry_indicator = (
        create_geometry_indicator(molecule)
    )

    # Move atoms apart before animation.
    # Use a radial expansion from the
    # center of the completed molecule.

    center = molecular_group.get_center()

    for atom, position in zip(
        atom_group,
        final_positions,
    ):

        initial_position = (
            center
            + (position - center) * 1.20
        )

        atom.move_to(initial_position)

    # ======================================
    # 2. Create persistent educational UI
    # ======================================

    title = make_text(
        molecule["name"],
        font_size=34,
        color=BLUE,
    )

    title.to_edge(
        UP,
        buff=0.35,
    )

    formula = make_text(
        format_formula(
            molecule["formula"]
        ),
        font_size=32,
        color=WHITE,
    )

    formula.next_to(
        title,
        DOWN,
        buff=0.18,
    )

    stage_title = make_text(
        STAGE_LABELS[0],
        font_size=24,
        color=YELLOW,
    )

    stage_title.next_to(
        formula,
        DOWN,
        buff=0.35,
    )

    panel = RoundedRectangle(
        width=3.85,
        height=1.65,
        corner_radius=0.15,
        stroke_color="#334155",
        stroke_width=1,
        fill_color="#1E293B",
        fill_opacity=1,
    )

    panel.to_edge(
        DOWN,
        buff=0.65,
    )

    composition = molecule[
        "validation"
    ]["composition"]

    composition_text = ", ".join(
        f"{count} {symbol}"
        for symbol, count
        in composition.items()
    )

    details = [

        f"Atoms: {composition_text}",

        get_bond_description(molecule),

        f"Geometry: "
        f"{molecule['geometry'].title()}",

    ]

    angle = molecule[
        "bond_angle_degrees"
    ]

    if angle is not None:

        details.append(
            f"Bond angle: {angle:g}°"
        )

    detail_group = VGroup(*[
        make_text(
            line,
            font_size=21,
            max_width=3.45,
        )
        for line in details
    ]).arrange(
        DOWN,
        buff=0.13,
    )

    if detail_group.height > 1.30:

        detail_group.scale_to_fit_height(
            1.30
        )

    detail_group.move_to(panel)

    disclaimer = make_text(
        "Schematic molecular model",
        font_size=15,
        color=GREY_B,
    )

    disclaimer.to_edge(
        DOWN,
        buff=0.22,
    )

    scene.add(
        title,
        formula,
        stage_title,
        panel,
        disclaimer,
    )

    # ======================================
    # 3. Frame-based stage timing
    # ======================================

    stage_boundaries = [
        round(total_frames * 0.20),
        round(total_frames * 0.45),
        round(total_frames * 0.70),
        total_frames,
    ]

    if sync_context is not None:

        stage_boundaries = [
            action["end_frame"]
            for action in action_timeline["actions"]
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

        if sync_context is not None:
            sync_context.execute_movement()
            sync_context.finish_action()
            return

        remaining = remaining_frames(
            boundary
        )

        if remaining > 0:

            scene.wait(
                remaining / fps
            )

    def update_stage_title(index):

        if sync_context is not None:

            weights = (
                [45, 55],
                [65, 35],
                [55, 45],
                [30, 20, 50],
            )[index]

            sync_context.begin_action(
                MOLECULAR_ACTION_IDS[index],
                weights,
            )

        new_title = make_text(
            STAGE_LABELS[index],
            font_size=24,
            color=YELLOW,
        )

        new_title.next_to(
            formula,
            DOWN,
            buff=0.35,
        )

        stage_title.become(new_title)

        print(
            f"[MOLECULE STAGE {index + 1}] "
            f"{STAGE_LABELS[index]}"
        )

    # ======================================
    # 4. Stage 1: Display individual atoms
    # ======================================

    update_stage_title(0)

    frames = remaining_frames(
        stage_boundaries[0]
    )

    reveal_frames = max(
        1,
        round(frames * 0.45),
    )

    if sync_context is not None:

        sync_context.execute_movement(
            FadeIn(atom_group)
        )

    else:

        scene.play(
            FadeIn(atom_group),
            run_time=reveal_frames / fps,
        )

    finish_stage(
        stage_boundaries[0]
    )

    # ======================================
    # 5. Stage 2: Arrange atoms
    # ======================================

    update_stage_title(1)

    frames = remaining_frames(
        stage_boundaries[1]
    )

    move_frames = max(
        1,
        round(frames * 0.65),
    )

    animations = [

        atom.animate.move_to(position)

        for atom, position in zip(
            atom_group,
            final_positions,
        )
    ]

    if sync_context is not None:

        sync_context.execute_movement(*animations)

    else:

        scene.play(
            *animations,
            run_time=move_frames / fps,
            rate_func=smooth,
        )

    finish_stage(
        stage_boundaries[1]
    )

    # ======================================
    # 6. Stage 3: Display chemical bonds
    # ======================================

    update_stage_title(2)

    # Ensure the atoms remain in front
    # of the bond lines.

    atom_group.set_z_index(2)
    bond_group.set_z_index(1)

    frames = remaining_frames(
        stage_boundaries[2]
    )

    bond_frames = max(
        1,
        round(frames * 0.55),
    )

    bond_animations = [
        Create(bond)
        for bond in bond_group
    ]

    if sync_context is not None:

        sync_context.execute_movement(*bond_animations)

    else:

        scene.play(
            *bond_animations,
            run_time=bond_frames / fps,
        )

    finish_stage(
        stage_boundaries[2]
    )

    # ======================================
    # 7. Stage 4: Explain geometry
    # ======================================

    update_stage_title(3)

    frames = remaining_frames(
        stage_boundaries[3]
    )

    reveal_frames = max(
        1,
        round(frames * 0.30),
    )

    animations = [
        FadeIn(detail_group)
    ]

    if len(geometry_indicator) > 0:

        geometry_indicator.set_z_index(3)

        animations.append(
            Create(geometry_indicator)
        )

    if sync_context is not None:

        sync_context.execute_movement(*animations)

    else:

        scene.play(
            *animations,
            run_time=reveal_frames / fps,
        )

    frames = remaining_frames(
        stage_boundaries[3]
    )

    if sync_context is not None:

        sync_context.execute_movement(
            Indicate(
                atom_group,
                color=GREEN,
                scale_factor=1.0,
            )
        )

    elif frames >= 6:

        highlight_frames = min(
            round(fps * 0.6),
            frames // 2,
        )

        scene.play(
            Indicate(
                atom_group,
                color=GREEN,
                scale_factor=1.0,
            ),
            run_time=highlight_frames / fps,
        )

    finish_stage(
        stage_boundaries[3]
    )

    # ======================================
    # 8. Generate validation report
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
            "Molecular animation "
            "duration mismatch."
        )

    report = {

        "status": (
            "molecule_render_completed"
        ),

        "molecule": molecule["name"],

        "formula": molecule["formula"],

        "geometry": molecule["geometry"],

        "atom_count": molecule["atom_count"],

        "bond_count": molecule["bond_count"],

        "bond_orders": [
            bond["order"]
            for bond
            in molecule["bonds"].values()
        ],

        "bond_angle_degrees": angle,

        "stage_count": 4,

        "requested_duration": (
            playback_duration
        ),

        "rendered_duration": round(
            rendered_duration, 6
        ),

        "duration_difference": round(
            difference, 6
        ),

        "structure_validated": (
            molecule["validation"]["valid"]
        ),

        "additional_ai_calls": 0,

    }

    if sync_context is not None:

        report["action_synchronization_report"] = (
            sync_context.get_synchronization_report()
        )

    print("\\n[MOLECULE RENDER REPORT]")

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
