
import math
import textwrap

from manim import (
    Text,
    VGroup,
    RoundedRectangle,
    Rectangle,
    FadeIn,
    WHITE,
    BLUE,
    GREEN,
    YELLOW,
    GREY,
    UP,
    DOWN,
    RIGHT,
    config,
)


def validate_process_timings(
    stages,
    segment_timings,
    total_duration,
):
    """Validate measured narration timings."""

    if not isinstance(segment_timings, list):
        raise ValueError(
            "Segment timings must be a list."
        )

    if len(stages) != len(segment_timings):
        raise ValueError(
            "Each process stage requires one narration segment."
        )

    previous_end = 0.0

    for index, (stage, timing) in enumerate(
        zip(stages, segment_timings)
    ):

        if timing["segment_number"] != index + 1:
            raise ValueError(
                "Incorrect segment ordering."
            )

        if (
            stage["label"].strip().casefold()
            != timing["label"].strip().casefold()
        ):
            raise ValueError(
                f"Stage label mismatch at stage {index + 1}."
            )

        start = float(
            timing["start_time_seconds"]
        )

        end = float(
            timing["end_time_seconds"]
        )

        duration = float(
            timing["duration_seconds"]
        )

        if not all(
            math.isfinite(value)
            for value in (start, end, duration)
        ):
            raise ValueError(
                "Invalid segment timing."
            )

        if duration <= 0 or end <= start:
            raise ValueError(
                "Segment duration must be positive."
            )

        if abs(start - previous_end) > 0.001:
            raise ValueError(
                "Segment timings are not continuous."
            )

        if abs((end - start) - duration) > 0.001:
            raise ValueError(
                "Segment duration mismatch."
            )

        previous_end = end

    if abs(previous_end - total_duration) > 0.05:
        raise ValueError(
            "Segment timings do not match scene duration."
        )

    return True


def create_readable_text(
    content,
    font_size,
    max_width,
    max_height,
    wrap_width,
    color=WHITE,
):

    wrapped = textwrap.fill(
        str(content),
        width=wrap_width,
        break_long_words=True,
        break_on_hyphens=False,
    )

    mob = Text(
        wrapped,
        font_size=font_size,
        color=color,
        line_spacing=0.8,
    )

    if mob.width > max_width:
        mob.scale_to_fit_width(max_width)

    if mob.height > max_height:
        mob.scale_to_fit_height(max_height)

    return mob


def render_synchronized_process(
    scene,
    component,
):
    """Render stages using measured audio timings."""

    stages = component.stages

    timings = component.config[
        "segment_timings"
    ]

    total_duration = float(
        component.config["total_duration"]
    )

    validate_process_timings(
        stages,
        timings,
        total_duration,
    )

    frame_width = config.frame_width
    frame_height = config.frame_height

    fps = float(config.frame_rate)

    portrait = frame_height > frame_width

    stage_count = len(stages)

    card_width = frame_width * 0.84
    card_height = frame_height * 0.23

    print(
        "[PROCESS SYNC] Starting synchronized rendering"
    )

    print(
        "[PROCESS SYNC] Target duration:",
        total_duration,
    )

    # ----------------------------------------
    # 1. Create persistent title
    # ----------------------------------------

    title = create_readable_text(
        component.title,
        font_size=36,
        max_width=frame_width * 0.85,
        max_height=frame_height * 0.12,
        wrap_width=24 if portrait else 48,
        color=BLUE,
    )

    title.to_edge(
        UP,
        buff=frame_height * 0.05,
    )

    # ----------------------------------------
    # 2. Create progress indicator
    # ----------------------------------------

    progress_width = frame_width * 0.82

    progress_bars = VGroup()

    for _ in stages:

        bar = Rectangle(
            width=(
                progress_width / stage_count
            ) * 0.85,
            height=0.10,
            stroke_width=0,
            fill_color=GREY,
            fill_opacity=0.5,
        )

        progress_bars.add(bar)

    progress_bars.arrange(
        RIGHT,
        buff=(
            progress_width / stage_count
        ) * 0.15,
    )

    progress_bars.to_edge(
        DOWN,
        buff=frame_height * 0.10,
    )

    # Add persistent elements without consuming
    # extra narration time.

    scene.add(title, progress_bars)

    origin = scene.renderer.time

    previous_group = None

    synchronization_report = []

    # ----------------------------------------
    # 3. Render individual timed stages
    # ----------------------------------------

    for index, (stage, timing) in enumerate(
        zip(stages, timings)
    ):

        stage_start = float(
            timing["start_time_seconds"]
        )

        stage_end = float(
            timing["end_time_seconds"]
        )

        duration = float(
            timing["duration_seconds"]
        )

        # Align each boundary to the nearest frame.
        target_end = origin + (
            round(stage_end * fps) / fps
        )

        actual_start = (
            scene.renderer.time - origin
        )

        stage_number = create_readable_text(
            f"Stage {index + 1} of {stage_count}",
            font_size=26,
            max_width=card_width,
            max_height=0.5,
            wrap_width=30,
            color=YELLOW,
        )

        stage_number.move_to([
            0,
            frame_height * 0.24,
            0,
        ])

        stage_color = component.COLORS[
            stage["color"]
        ]

        card = RoundedRectangle(
            width=card_width,
            height=card_height,
            corner_radius=0.20,
            stroke_color=stage_color,
            stroke_width=3,
            fill_color=stage_color,
            fill_opacity=0.20,
        )

        card.move_to([
            0,
            frame_height * 0.04,
            0,
        ])

        label = create_readable_text(
            stage["label"],
            font_size=42,
            max_width=card_width * 0.85,
            max_height=card_height * 0.75,
            wrap_width=18 if portrait else 30,
            color=WHITE,
        )

        label.move_to(card.get_center())

        stage_group = VGroup(
            stage_number,
            card,
            label,
        )

        description_text = stage.get(
            "description", ""
        )

        if (
            component.show_descriptions
            and description_text.strip()
        ):

            description = create_readable_text(
                description_text,
                font_size=30,
                max_width=frame_width * 0.82,
                max_height=frame_height * 0.20,
                wrap_width=25 if portrait else 55,
                color=WHITE,
            )

            description.move_to([
                0,
                -frame_height * 0.22,
                0,
            ])

            stage_group.add(description)

        # Remove the previous stage exactly
        # when the next narration segment starts.

        if previous_group is not None:
            scene.remove(previous_group)

        remaining_frames = round(
            (target_end - scene.renderer.time) * fps
        )

        if remaining_frames < 1:
            raise ValueError(
                f"Insufficient time for stage {index + 1}."
            )

        # Reveal animation is included inside
        # the measured segment duration.

        reveal_frames = min(
            round(0.3 * fps),
            max(1, remaining_frames // 5),
        )

        reveal_frames = max(1, reveal_frames)

        animations = [
            FadeIn(
                stage_group,
                shift=UP * 0.08,
            )
        ]

        if component.animate_flow:

            animations.append(
                progress_bars[index]
                .animate.set_fill(
                    GREEN,
                    opacity=1,
                )
            )

        else:

            progress_bars[index].set_fill(
                GREEN,
                opacity=1,
            )

        scene.play(
            *animations,
            run_time=reveal_frames / fps,
        )

        # Keep the stage visible until its
        # corresponding narration finishes.

        hold_frames = round(
            (target_end - scene.renderer.time) * fps
        )

        if hold_frames > 0:

            scene.wait(
                hold_frames / fps
            )

        actual_end = (
            scene.renderer.time - origin
        )

        synchronization_report.append({
            "stage": index + 1,
            "label": stage["label"],
            "target_start": stage_start,
            "target_end": stage_end,
            "actual_start": actual_start,
            "actual_end": actual_end,
            "end_difference": (
                actual_end - stage_end
            ),
        })

        print(
            f"[PROCESS SYNC] Stage {index + 1}: "
            f"{stage['label']}"
        )

        print(
            f"  Audio duration: {duration:.3f}s"
        )

        print(
            f"  Target: {stage_start:.3f}s "
            f"to {stage_end:.3f}s"
        )

        print(
            f"  Rendered: {actual_start:.3f}s "
            f"to {actual_end:.3f}s"
        )

        print(
            f"  End difference: "
            f"{actual_end - stage_end:+.3f}s"
        )

        previous_group = stage_group

    # Do not add a separate completion animation.
    # It would consume time outside the narration.

    rendered_duration = (
        scene.renderer.time - origin
    )

    print(
        "[PROCESS SYNC] Completed:",
        rendered_duration,
    )

    return {
        "title": title,
        "progress_bars": progress_bars,
        "metadata": component.get_metadata(),
        "synchronization_report": (
            synchronization_report
        ),
    }
