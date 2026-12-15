
from manim import *


def fitted_text(value, width=3.8, size=26):

    label = Text(str(value), font_size=size)

    if label.width > width:
        label.scale_to_fit_width(width)

    return label


def make_leaf():

    leaf = VMobject(
        color=GREEN,
        fill_color=GREEN,
        fill_opacity=0.85
    )

    leaf.set_points_as_corners([
        [-0.5, 0, 0],
        [-0.2, 0.28, 0],
        [0.2, 0.32, 0],
        [0.55, 0, 0],
        [0.2, -0.25, 0],
        [-0.2, -0.20, 0],
        [-0.5, 0, 0]
    ])

    leaf.make_smooth()

    vein = Line(
        LEFT * 0.42,
        RIGHT * 0.42,
        color=GREEN_E,
        stroke_width=2
    )

    return VGroup(leaf, vein)


def make_plant():

    stem = Line(
        DOWN * 1.15,
        UP * 1.45,
        color=GREEN,
        stroke_width=8
    )

    leaves = VGroup()

    for x, y, angle in [
        (-0.52, 0.95, -0.4),
        (0.52, 0.55, 0.4),
        (-0.52, 0.10, -0.4),
        (0.52, -0.35, 0.4)
    ]:

        leaf = make_leaf()

        leaf.rotate(angle)
        leaf.move_to([x, y, 0])

        leaves.add(leaf)

    roots = VGroup()

    for x in [-0.65, -0.3, 0, 0.3, 0.65]:

        roots.add(
            Line(
                DOWN * 1.15,
                [x, -1.9, 0],
                color="#B88A59",
                stroke_width=4
            )
        )

    return VGroup(stem, leaves, roots)


def make_sun():

    disk = Circle(
        radius=0.28,
        color=YELLOW,
        fill_color=YELLOW,
        fill_opacity=1
    )

    rays = VGroup()

    for index in range(8):

        ray = Line(
            RIGHT * 0.35,
            RIGHT * 0.48,
            color=YELLOW,
            stroke_width=3
        )

        ray.rotate(
            index * TAU / 8,
            about_point=ORIGIN
        )

        rays.add(ray)

    return VGroup(disk, rays)


def make_particle(color=BLUE, radius=0.075):

    return Dot(
        radius=radius,
        color=color
    )


def make_membrane():

    outer = Ellipse(
        width=2.4,
        height=1.6,
        color=TEAL,
        fill_color=TEAL,
        fill_opacity=0.08
    )

    inner = outer.copy().scale(0.91)

    return VGroup(outer, inner)


def make_cell():

    membrane = make_membrane()

    nucleus = Circle(
        radius=0.32,
        color=PURPLE,
        fill_color=PURPLE,
        fill_opacity=0.4
    )

    return VGroup(
        membrane, nucleus
    )


def animate_transfer(
    scene,
    start,
    end,
    color,
    duration=1.0
):

    arrow = Arrow(
        start,
        end,
        buff=0.08,
        color=color,
        stroke_width=3
    )

    marker = make_particle(color)

    marker.move_to(
        arrow.get_start()
    )

    scene.play(
        FadeIn(arrow),
        run_time=0.2
    )

    scene.add(marker)

    scene.play(
        MoveAlongPath(marker, arrow),
        rate_func=linear,
        run_time=max(
            0.2, duration - 0.4
        )
    )

    scene.play(
        FadeOut(marker),
        FadeOut(arrow),
        run_time=0.2
    )
