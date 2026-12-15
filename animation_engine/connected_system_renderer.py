
from manim import *

from stem_engine.connected_system_compiler import (
    compile_connected_system
)


def fitted_text(value, width, size=24):

    label = Text(str(value), font_size=size)

    if label.width > width:
        label.scale_to_fit_width(width)

    return label


def make_component(name, color, physical=False):

    shape = RoundedRectangle(
        width=1.65,
        height=1.05,
        corner_radius=0.12,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.10
    )

    label = fitted_text(
        name, 1.48, 23
    )

    if not physical:

        label.move_to(shape)

        return VGroup(shape, label)

    if name == "Compressor":

        symbol = VGroup(
            Circle(
                radius=0.24,
                color=color
            ),
            Triangle(
                color=color,
                fill_opacity=0.5
            ).scale(0.12).rotate(-PI / 2)
        )

    elif name in (
        "Condenser", "Evaporator"
    ):

        points = [
            [-0.46, 0.18, 0],
            [0.46, 0.18, 0],
            [0.46, 0.06, 0],
            [-0.46, 0.06, 0],
            [-0.46, -0.06, 0],
            [0.46, -0.06, 0],
            [0.46, -0.18, 0],
            [-0.46, -0.18, 0]
        ]

        symbol = VMobject(
            color=color,
            stroke_width=3
        )

        symbol.set_points_as_corners(
            points
        )

    else:

        left = Triangle(
            color=color
        ).scale(0.18).rotate(-PI / 2)

        right = Triangle(
            color=color
        ).scale(0.18).rotate(PI / 2)

        symbol = VGroup(
            left, right
        ).arrange(RIGHT, buff=0)

    symbol.move_to(
        shape.get_center() + UP * 0.15
    )

    label.move_to(
        shape.get_center() + DOWN * 0.33
    )

    return VGroup(shape, symbol, label)


def render_connected_system(scene):

    model = compile_connected_system(
        scene.package,
        scene.scene_data
    )

    duration = float(
        scene.target_duration
    )

    if not model or duration < 8:
        return False

    names = model["nodes"]
    physical = model["model"] == "vapor_compression"

    title = fitted_text(
        scene.scene_data.get(
            "scene_title", "Connected system"
        ),
        3.9,
        32
    ).move_to(UP * 3.15)

    positions = [
        LEFT * 1.04 + UP * 1.45,
        RIGHT * 1.04 + UP * 1.45,
        RIGHT * 1.04 + DOWN * 1.45,
        LEFT * 1.04 + DOWN * 1.45
    ]

    if len(names) == 2:

        positions = [
            UP * 1.3,
            DOWN * 1.3
        ]

    elif len(names) == 3:

        positions = [
            UP * 1.65,
            ORIGIN,
            DOWN * 1.65
        ]

    components = {}

    for index, name in enumerate(names):

        color = BLUE

        if physical:

            color = (
                RED
                if name in (
                    "Compressor", "Condenser"
                )
                else BLUE
            )

        components[name] = make_component(
            name, color, physical
        ).move_to(positions[index])

    arrows = []

    for edge in model["edges"]:

        a = components[edge["source"]]
        b = components[edge["target"]]

        color = YELLOW

        if physical:

            color = (
                RED
                if edge["label"] == "High pressure"
                else BLUE
            )

        arrow = make_directional_arrow(
            a, b, color
        )

        arrows.append((edge, arrow))

    diagram = VGroup(
        *[arrow for _, arrow in arrows],
        *components.values()
    )

    if physical:

        center = fitted_text(
            "Refrigerant\ncirculation",
            1.8,
            23
        ).move_to(ORIGIN)

        heat_out = fitted_text(
            "Heat released",
            1.7,
            18
        ).move_to(
            RIGHT * 1.04 + UP * 2.3
        )

        heat_in = fitted_text(
            "Heat absorbed",
            1.7,
            18
        ).move_to(
            LEFT * 1.04 + DOWN * 2.3
        )

        heat_out.set_color(RED)
        heat_in.set_color(BLUE)

        diagram.add(
            center, heat_out, heat_in
        )

    if diagram.width > 4.0:
        diagram.scale_to_fit_width(4.0)

    if diagram.height > 5.1:
        diagram.scale_to_fit_height(5.1)

    diagram.move_to(ORIGIN)

    footer = fitted_text(
        "Illustrative system diagram",
        3.8,
        19
    ).move_to(DOWN * 3.2)

    scene.play(
        FadeIn(title),
        FadeIn(diagram),
        FadeIn(footer),
        run_time=0.7
    )

    # Highlight components mentioned in narration.

    focus = [
        name for name in model.get("focus", [])
        if name in components
    ]

    if focus:

        scene.play(
            *[
                Indicate(
                    components[name],
                    color=YELLOW
                )
                for name in focus
            ],
            run_time=0.8
        )

    elapsed = 1.5 if focus else 0.7

    remaining = max(
        0.5,
        duration - elapsed - 0.5
    )

    if physical:

        # Start the circulation at the first
        # component relevant to this scene.

        start = next(
            (
                index
                for index, (edge, _) in enumerate(arrows)
                if edge["source"] in focus
            ),
            0
        )

        arrows = arrows[start:] + arrows[:start]

    per_edge = remaining / len(arrows)

    for edge, arrow in arrows:

        marker = Dot(
            arrow.get_start(),
            radius=0.075,
            color=YELLOW
        )

        caption = fitted_text(
            edge["label"],
            3.7,
            22
        ).move_to(DOWN * 2.75)

        scene.play(
            FadeIn(caption),
            run_time=0.15
        )

        scene.add(marker)

        scene.play(
            MoveAlongPath(marker, arrow),
            run_time=max(
                0.2,
                per_edge - 0.3
            ),
            rate_func=linear
        )

        scene.remove(marker)

        scene.play(
            FadeOut(caption),
            run_time=0.15
        )

    print(
        "[CONNECTED_SYSTEM_RENDERED]",
        scene.scene_data.get("scene_number"),
        model["model"],
        len(model["nodes"]),
        len(model["edges"])
    )

    return True


# DIRECTIONAL_FLOW_CORRECTION_A13

def make_directional_arrow(source, target, color):

    import numpy as np

    a = source[0]
    b = target[0]

    delta = b.get_center() - a.get_center()

    distance = float(np.linalg.norm(delta))

    if distance <= 1e-8:
        raise ValueError("Overlapping system components")

    unit = delta / distance

    def boundary_distance(shape):

        values = []

        if abs(unit[0]) > 1e-8:
            values.append(
                shape.width / (2 * abs(unit[0]))
            )

        if abs(unit[1]) > 1e-8:
            values.append(
                shape.height / (2 * abs(unit[1]))
            )

        return min(values)

    start = (
        a.get_center()
        + unit * (boundary_distance(a) + 0.035)
    )

    end = (
        b.get_center()
        - unit * (boundary_distance(b) + 0.035)
    )

    if np.dot(end - start, unit) <= 0:

        raise ValueError(
            "Insufficient space for directional arrow"
        )

    arrow = Arrow(
        start=start,
        end=end,
        buff=0,
        color=color,
        stroke_width=4,
        max_tip_length_to_length_ratio=0.20
    )

    if np.dot(
        arrow.get_end() - arrow.get_start(),
        unit
    ) <= 0:

        raise RuntimeError(
            "Arrow direction validation failed"
        )

    return arrow

