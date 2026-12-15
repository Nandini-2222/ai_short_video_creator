
from manim import (
    VGroup,
    Circle,
    Ellipse,
    Line,
    RoundedRectangle,
    CubicBezier,
    Text,
    BLUE,
    GREEN,
    GREEN_D,
    YELLOW,
    WHITE,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    ORIGIN,
)

import numpy as np


def create_plant(scale=1.0):
    """Create a reusable plant with named visual parts."""

    soil = RoundedRectangle(
        width=2.6,
        height=0.65,
        corner_radius=0.12,
        stroke_width=0,
        fill_color="#795334",
        fill_opacity=1,
    )

    soil.move_to(DOWN * 1.15)

    stem = Line(
        DOWN * 0.9,
        UP * 1.1,
        color=GREEN_D,
        stroke_width=8,
    )

    left_leaf = Ellipse(
        width=1.15,
        height=0.48,
        color=GREEN,
        fill_opacity=1,
    )

    left_leaf.rotate(-0.45)
    left_leaf.move_to(
        LEFT * 0.48 + UP * 0.25
    )

    right_leaf = Ellipse(
        width=1.15,
        height=0.48,
        color=GREEN,
        fill_opacity=1,
    )

    right_leaf.rotate(0.45)
    right_leaf.move_to(
        RIGHT * 0.48 + UP * 0.65
    )

    top_leaf = Ellipse(
        width=0.75,
        height=0.38,
        color=GREEN,
        fill_opacity=1,
    )

    top_leaf.rotate(1.0)
    top_leaf.move_to(UP * 1.1)

    leaves = VGroup(
        left_leaf,
        right_leaf,
        top_leaf,
    )

    roots = VGroup(
        Line(
            DOWN * 0.85,
            DOWN * 1.4,
        ),
        Line(
            DOWN * 1.0,
            DOWN * 1.35 + LEFT * 0.45,
        ),
        Line(
            DOWN * 1.0,
            DOWN * 1.35 + RIGHT * 0.45,
        ),
    )

    roots.set_color("#e2c39d")
    roots.set_stroke(width=3)

    plant = VGroup(
        soil,
        roots,
        stem,
        leaves,
    )

    plant.scale(scale)

    return {
        "group": plant,
        "soil": soil,
        "roots": roots,
        "stem": stem,
        "leaves": leaves,
    }


def create_sun(radius=0.32):
    """Create a reusable sun with light rays."""

    disk = Circle(
        radius=radius,
        color=YELLOW,
        fill_opacity=1,
    )

    rays = VGroup()

    for angle in np.linspace(
        0,
        2 * np.pi,
        8,
        endpoint=False,
    ):

        direction = np.array([
            np.cos(angle),
            np.sin(angle),
            0,
        ])

        ray = Line(
            direction * radius * 1.25,
            direction * radius * 1.65,
            color=YELLOW,
            stroke_width=3,
        )

        rays.add(ray)

    return VGroup(disk, rays)


def create_water_droplet(scale=1.0):
    """Create a reusable water droplet."""

    top = UP * 0.28
    bottom = DOWN * 0.22

    left_curve = CubicBezier(
        top,
        LEFT * 0.35,
        LEFT * 0.25 + DOWN * 0.22,
        bottom,
    )

    right_curve = CubicBezier(
        bottom,
        RIGHT * 0.25 + DOWN * 0.22,
        RIGHT * 0.35,
        top,
    )

    droplet = left_curve.copy()

    droplet.append_points(
        right_curve.points
    )

    droplet.set_stroke(BLUE, width=2)
    droplet.set_fill(BLUE, opacity=0.9)

    droplet.scale(scale)

    return droplet


def create_gas_particle(
    label="CO2",
    color=WHITE,
    radius=0.28,
):
    """Create a labelled gas symbol."""

    circle = Circle(
        radius=radius,
        color=color,
        fill_color=color,
        fill_opacity=0.12,
        stroke_width=2,
    )

    text = Text(
        label,
        font_size=18,
        color=color,
    )

    if text.width > circle.width * 0.8:

        text.scale_to_fit_width(
            circle.width * 0.8
        )

    text.move_to(circle)

    return VGroup(circle, text)
