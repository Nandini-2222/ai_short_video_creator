
"""Reusable structured educational animations."""

import math
import textwrap
import numpy as np

from manim import (
    Text, VGroup, Dot, Arrow, Line,
    RoundedRectangle, FadeIn, FadeOut,
    Create, MoveAlongPath,
    UP, DOWN, WHITE, BLUE_B,
    GREEN, YELLOW, config
)

from stem_engine.dynamic_visual_planner import (
    plan_dynamic_visual
)


def fitted_text(value, size, width, height,
                color=WHITE, wrap=24):

    obj = Text(
        textwrap.fill(str(value), width=wrap),
        font_size=size,
        color=color
    )

    if obj.width > width:
        obj.scale_to_fit_width(width)

    if obj.height > height:
        obj.scale_to_fit_height(height)

    return obj


def make_title(plan):

    return fitted_text(
        plan["title"],
        30, 3.8, 0.75,
        BLUE_B, 28
    ).to_edge(UP, buff=0.35)


def make_card(description):

    box = RoundedRectangle(
        width=3.85,
        height=1.35,
        corner_radius=0.12,
        stroke_color=BLUE_B,
        fill_color="#18263A",
        fill_opacity=1
    ).to_edge(DOWN, buff=0.3)

    text = fitted_text(
        description,
        23, 3.45, 1.05,
        WHITE, 32
    ).move_to(box)

    return VGroup(box, text)


def make_node(label, position, width=1.35):

    box = RoundedRectangle(
        width=width,
        height=0.68,
        corner_radius=0.12,
        stroke_color=BLUE_B,
        fill_color="#18263A",
        fill_opacity=1
    ).move_to(position)

    text = fitted_text(
        label, 22,
        width - 0.16, 0.52,
        WHITE, 14
    ).move_to(box)

    return VGroup(box, text)


def build_graph_layout(plan):

    title = make_title(plan)

    edges = plan["edges"]

    names = {}

    for edge in edges:
        for label in (
            edge["source"],
            edge["target"]
        ):
            names.setdefault(
                label.casefold(), label
            )

    count = len(names)

    if not 3 <= count <= 6:
        raise ValueError("Unsupported node count.")

    nodes = {}

    if plan["kind"] == "cycle":

        for index, (key, label) in enumerate(
            names.items()
        ):

            angle = (
                math.pi / 2
                - 2 * math.pi * index / count
            )

            position = np.array([
                1.23 * math.cos(angle),
                0.4 + 1.65 * math.sin(angle),
                0
            ])

            nodes[key] = make_node(
                label, position, 1.12
            )

    else:

        # Two-column layout avoids a crowded
        # six-component vertical stack.

        rows = math.ceil(count / 2)

        for index, (key, label) in enumerate(
            names.items()
        ):

            row = index // 2
            column = index % 2

            position = np.array([
                -1.02 if column == 0 else 1.02,
                1.9 - row * 1.45,
                0
            ])

            nodes[key] = make_node(
                label, position, 1.55
            )

    arrows = []

    for edge in edges:

        start = nodes[
            edge["source"].casefold()
        ]

        end = nodes[
            edge["target"].casefold()
        ]

        direction = (
            end.get_center()
            - start.get_center()
        )

        direction /= np.linalg.norm(direction)

        start_point = start[0].get_boundary_point(
            direction
        )

        end_point = end[0].get_boundary_point(
            -direction
        )

        arrow = Arrow(
            start_point,
            end_point,
            buff=0.06,
            stroke_width=3,
            color=BLUE_B,
            max_tip_length_to_length_ratio=0.2
        )

        arrows.append(arrow)

    return title, nodes, arrows


def build_comparison_layout(plan):

    title = make_title(plan)
    first = plan["comparisons"][0]

    panels = VGroup()

    for index, key in enumerate(
        ["left_label", "right_label"]
    ):

        color = BLUE_B if index == 0 else GREEN

        box = RoundedRectangle(
            width=1.8,
            height=3.6,
            corner_radius=0.15,
            stroke_color=color,
            fill_color="#18263A",
            fill_opacity=1
        ).move_to([
            -1.02 if index == 0 else 1.02,
            0.45, 0
        ])

        label = fitted_text(
            first[key],
            25, 1.55, 0.65,
            color, 14
        )

        label.move_to(
            box.get_top() + DOWN * 0.48
        )

        panels.add(VGroup(box, label))

    return title, panels


def render_graph(scene, plan, duration):

    title, nodes, arrows = build_graph_layout(plan)

    scene.play(
        FadeIn(title),
        *[FadeIn(node) for node in nodes.values()],
        run_time=duration * 0.12
    )

    event_time = (
        duration * 0.82 / len(plan["edges"])
    )

    for edge, arrow in zip(
        plan["edges"], arrows
    ):

        start = nodes[
            edge["source"].casefold()
        ]

        end = nodes[
            edge["target"].casefold()
        ]

        card = make_card(edge["description"])

        scene.play(
            Create(arrow),
            start[0].animate.set_stroke(YELLOW),
            FadeIn(card),
            run_time=event_time * 0.22
        )

        marker = Dot(
            arrow.get_start(),
            radius=0.065,
            color=YELLOW
        )

        scene.add(marker)

        path = Line(
            arrow.get_start(),
            arrow.get_end()
        )

        scene.play(
            MoveAlongPath(marker, path),
            run_time=event_time * 0.38
        )

        scene.play(
            end[0].animate.set_stroke(GREEN),
            run_time=event_time * 0.12
        )

        scene.wait(event_time * 0.18)

        scene.play(
            FadeOut(marker),
            FadeOut(card),
            start[0].animate.set_stroke(BLUE_B),
            run_time=event_time * 0.10
        )


def render_comparison(scene, plan, duration):

    title, panels = build_comparison_layout(plan)

    scene.play(
        FadeIn(title),
        FadeIn(panels),
        run_time=duration * 0.12
    )

    event_time = (
        duration * 0.82
        / len(plan["comparisons"])
    )

    for row in plan["comparisons"]:

        values = VGroup()

        for index, key in enumerate(
            ["left_value", "right_value"]
        ):

            value = fitted_text(
                row[key],
                25, 1.48, 1.65,
                WHITE, 15
            ).move_to(
                panels[index][0].get_center()
                + DOWN * 0.2
            )

            values.add(value)

        card = make_card(
            row["description"]
        )

        scene.play(
            FadeIn(values),
            FadeIn(card),
            panels[0][0].animate.set_stroke(YELLOW),
            panels[1][0].animate.set_stroke(YELLOW),
            run_time=event_time * 0.22
        )

        scene.wait(event_time * 0.66)

        scene.play(
            FadeOut(values),
            FadeOut(card),
            panels[0][0].animate.set_stroke(BLUE_B),
            panels[1][0].animate.set_stroke(GREEN),
            run_time=event_time * 0.12
        )


def render_structured_dynamic(scene):

    if scene.package.get(
        "requested_dimension"
    ) == "3d":
        return False

    plan = plan_dynamic_visual(
        scene.scene_data,
        scene.package
    )

    if not plan:
        return False

    kind = plan["kind"]

    if kind not in (
        "cycle", "architecture", "comparison"
    ):
        return False

    duration = float(scene.target_duration)

    if duration < 6:
        return False

    if kind == "comparison":
        render_comparison(
            scene, plan, duration
        )
    else:
        render_graph(
            scene, plan, duration
        )

    print(
        "[STRUCTURED DYNAMIC]",
        kind,
        "| Factual verification: pending"
    )

    return True
