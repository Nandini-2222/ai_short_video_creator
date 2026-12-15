
"""Reusable narration-grounded timeline animation."""

import textwrap

from manim import (
    Text, VGroup, Line, Dot,
    FadeIn, FadeOut, Create,
    RoundedRectangle, MoveAlongPath,
    UP, DOWN, LEFT, RIGHT,
    WHITE, BLUE_B, YELLOW, GREEN,
    config
)

from stem_engine.dynamic_visual_planner import (
    plan_dynamic_visual
)


def fit_text(value, size, width, color=WHITE):

    obj = Text(
        textwrap.fill(str(value), width=30),
        font_size=size,
        color=color
    )

    if obj.width > width:
        obj.scale_to_fit_width(width)

    return obj


def build_timeline_layout(plan):

    events = plan["events"]

    if not 1 <= len(events) <= 4:
        raise ValueError("Invalid timeline event count.")

    title = fit_text(
        plan["title"], 30, 3.8, BLUE_B
    ).to_edge(UP, buff=0.4)

    subtitle = fit_text(
        "Historical timeline", 20, 3.6
    ).next_to(title, DOWN, buff=0.18)

    # Reserve an independent description-card region.
    card_height = 1.45
    card_bottom_margin = 0.28

    card_top = (
        -config.frame_height / 2
        + card_bottom_margin
        + card_height
    )

    timeline_top = (
        subtitle.get_bottom()[1] - 0.65
    )

    timeline_bottom = card_top + 0.55

    if timeline_top - timeline_bottom < 1.8:
        raise ValueError(
            "Insufficient safe timeline space."
        )

    axis = Line(
        UP * timeline_top + LEFT * 1.5,
        UP * timeline_bottom + LEFT * 1.5,
        color=BLUE_B,
        stroke_width=4
    )

    nodes = VGroup()
    labels = VGroup()

    for index, event in enumerate(events):

        fraction = (
            index / (len(events) - 1)
            if len(events) > 1 else 0.5
        )

        position = axis.point_from_proportion(
            fraction
        )

        node = Dot(
            position,
            radius=0.075,
            color=WHITE
        )

        label = fit_text(
            event["date"], 22, 2.4
        ).next_to(node, RIGHT, buff=0.18)

        nodes.add(node)
        labels.add(label)

    return title, subtitle, axis, nodes, labels


def render_dynamic_timeline(scene):

    plan = plan_dynamic_visual(
        scene.scene_data,
        scene.package
    )

    if not plan or plan["kind"] != "timeline":
        return False

    if scene.package.get("requested_dimension") == "3d":
        return False

    duration = float(scene.target_duration)

    if duration < 6:
        return False

    events = plan["events"]

    title, subtitle, axis, nodes, labels = (
        build_timeline_layout(plan)
    )

    intro_time = duration * 0.10

    # Reserve the remaining duration for final padding.
    event_time = duration * 0.84 / len(events)

    scene.play(
        FadeIn(title),
        FadeIn(subtitle),
        Create(axis),
        FadeIn(nodes),
        FadeIn(labels),
        run_time=intro_time
    )

    marker = Dot(
        nodes[0].get_center(),
        radius=0.12,
        color=YELLOW
    )

    scene.add(marker)

    for index, event in enumerate(events):

        if index > 0:

            path = Line(
                marker.get_center(),
                nodes[index].get_center()
            )

            scene.play(
                MoveAlongPath(marker, path),
                run_time=event_time * 0.18
            )

        else:
            scene.wait(event_time * 0.18)

        description = fit_text(
            event["description"],
            23,
            3.45
        )

        if description.height > 1.0:
            description.scale_to_fit_height(1.0)

        box = RoundedRectangle(
            width=3.85,
            height=1.45,
            corner_radius=0.15,
            stroke_color=BLUE_B,
            fill_color="#18263A",
            fill_opacity=1
        ).to_edge(DOWN, buff=0.28)

        description.move_to(box)

        card = VGroup(box, description)

        scene.play(
            nodes[index].animate.set_color(GREEN),
            labels[index].animate.set_color(YELLOW),
            FadeIn(card),
            run_time=event_time * 0.14
        )

        scene.wait(event_time * 0.58)

        scene.play(
            FadeOut(card),
            run_time=event_time * 0.10
        )

    print(
        "[DYNAMIC TIMELINE]",
        "Events:", len(events),
        "| Provenance:", plan["provenance"],
        "| Factual verification: pending"
    )

    return True
