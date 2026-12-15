
import math
import numpy as np

from manim import (
    Circle,
    Line,
    Arrow,
    Rectangle,
    VMobject,
    VGroup,
    Text,
    BLUE,
    WHITE,
    YELLOW,
    GREY,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    ORIGIN,
)


def create_ball(
    radius=0.18,
    color=BLUE,
):
    """Create a reusable moving physical object."""

    ball = Circle(
        radius=radius,
        stroke_color=color,
        stroke_width=2,
        fill_color=color,
        fill_opacity=1,
    )

    reflection = Circle(
        radius=radius * 0.25,
        stroke_width=0,
        fill_color=WHITE,
        fill_opacity=0.45,
    )

    reflection.move_to(
        ball.get_center()
        + UP * radius * 0.35
        + LEFT * radius * 0.35
    )

    return VGroup(ball, reflection)


def create_ground(
    width=3.6,
    height=0.15,
    color=GREY,
):
    """Create a reusable ground surface."""

    surface = Rectangle(
        width=width,
        height=height,
        stroke_width=0,
        fill_color=color,
        fill_opacity=0.8,
    )

    markings = VGroup()

    for x in np.linspace(
        -width / 2 + 0.1,
        width / 2 - 0.1,
        12,
    ):

        marking = Line(
            [x, -height / 2, 0],
            [x - 0.08, -height / 2 - 0.1, 0],
            color=color,
            stroke_width=2,
        )

        markings.add(marking)

    return {
        "group": VGroup(surface, markings),
        "surface": surface,
        "markings": markings,
    }


def create_force_arrow(
    length=0.65,
    direction="down",
    label="Force",
    color=YELLOW,
):
    """Create a directional force indicator."""

    directions = {
        "up": UP,
        "down": DOWN,
        "left": LEFT,
        "right": RIGHT,
    }

    if direction not in directions:

        raise ValueError(
            f"Unsupported direction: {direction}"
        )

    arrow = Arrow(
        ORIGIN,
        directions[direction] * length,
        buff=0,
        color=color,
        stroke_width=4,
        max_tip_length_to_length_ratio=0.25,
    )

    caption = Text(
        label,
        font_size=20,
        color=color,
    )

    caption.next_to(
        arrow,
        RIGHT if direction in ("up", "down")
        else UP,
        buff=0.1,
    )

    return {
        "group": VGroup(arrow, caption),
        "arrow": arrow,
        "label": caption,
    }


def create_spring(
    length=1.8,
    width=0.45,
    coils=8,
    color=WHITE,
):
    """Create a reusable spring geometry."""

    if length <= 0 or width <= 0:

        raise ValueError(
            "Spring dimensions must be positive."
        )

    if (
        isinstance(coils, bool)
        or not isinstance(coils, int)
        or not 2 <= coils <= 40
    ):

        raise ValueError(
            "Coils must be between 2 and 40."
        )

    points = [
        [0, length / 2, 0]
    ]

    for index in range(1, coils * 2 + 1):

        x = (
            width / 2
            if index % 2
            else -width / 2
        )

        y = (
            length / 2
            - length * index / (coils * 2 + 1)
        )

        points.append([x, y, 0])

    points.append(
        [0, -length / 2, 0]
    )

    spring = VMobject(
        color=color,
        stroke_width=3,
    )

    spring.set_points_as_corners(
        np.array(points)
    )

    return spring


def create_support(
    width=1.6,
    height=0.15,
    color=GREY,
):
    """Create a support for suspended objects."""

    support = Rectangle(
        width=width,
        height=height,
        stroke_width=0,
        fill_color=color,
        fill_opacity=1,
    )

    pivot = Circle(
        radius=0.06,
        color=WHITE,
        fill_opacity=1,
    )

    pivot.move_to(
        support.get_bottom()
    )

    return {
        "group": VGroup(support, pivot),
        "support": support,
        "pivot": pivot,
    }
