
from manim import *

from stem_engine.mechanism_visual_compiler import (
    compile_mechanism_scene
)


def fitted_label(value, size=26, width=3.7):

    label = Text(
        str(value),
        font_size=size,
        color=WHITE
    )

    if label.width > width:
        label.scale_to_fit_width(width)

    return label


def entity_card(value, color):

    shape = RoundedRectangle(
        width=1.45,
        height=1.8,
        corner_radius=0.15,
        color=color,
        fill_color=color,
        fill_opacity=0.2
    )

    label = fitted_label(
        value,
        size=25,
        width=1.25
    )

    label.move_to(shape)

    return VGroup(shape, label)


def moving_markers(
    scene, start, end, color, duration
):

    tracker = ValueTracker(0)

    dots = VGroup(*[
        Dot(radius=0.065, color=color)
        for _ in range(5)
    ])

    def update(group):

        for index, dot in enumerate(group):

            progress = (
                tracker.get_value()
                + index / 5
            ) % 1.0

            dot.move_to(
                start + (end - start) * progress
            )

    update(dots)

    dots.add_updater(update)

    scene.add(dots)

    scene.play(
        tracker.animate.set_value(3),
        run_time=duration,
        rate_func=linear
    )

    dots.clear_updaters()

    scene.remove(dots)


def animate_energy(scene, item, duration):

    source = (
        item.get("source")
        or item["subject"]
    )

    destination = item["destination"]

    left = entity_card(
        source, RED_C
    ).move_to(LEFT * 1.25)

    right = entity_card(
        destination, BLUE_C
    ).move_to(RIGHT * 1.25)

    start = left.get_right()
    end = right.get_left()

    objects = VGroup(left, right)

    if item.get("through"):

        wall = Rectangle(
            width=0.15,
            height=2.2,
            color=GREY_B,
            fill_opacity=0.65
        )

        wall_label = fitted_label(
            item["through"],
            size=23
        ).move_to(DOWN * 1.5)

        objects.add(wall, wall_label)

    arrow = Arrow(
        start,
        end,
        buff=0.02,
        color=ORANGE,
        stroke_width=4
    )

    objects.add(arrow)

    action = fitted_label(
        item["subject"],
        size=27
    ).move_to(UP * 1.7)

    objects.add(action)

    scene.play(
        FadeIn(objects),
        run_time=duration * 0.15
    )

    moving_markers(
        scene,
        start,
        end,
        ORANGE,
        duration * 0.70
    )

    scene.wait(duration * 0.10)

    scene.play(
        FadeOut(objects),
        run_time=duration * 0.05
    )


def animate_flow(scene, item, duration):

    component = item["through"]

    color = (
        YELLOW
        if item["primitive"] == "electrical_flow"
        else BLUE_C
    )

    channel = RoundedRectangle(
        width=3.6,
        height=1.3,
        corner_radius=0.2,
        color=GREY_B,
        fill_color=color,
        fill_opacity=0.15
    )

    label = fitted_label(
        component,
        size=25
    ).next_to(channel, UP, buff=0.4)

    subject = fitted_label(
        item["subject"],
        size=27
    ).next_to(channel, DOWN, buff=0.4)

    start = LEFT * 1.55
    end = RIGHT * 1.55

    arrow = Arrow(
        start,
        end,
        buff=0,
        color=color,
        stroke_width=4
    )

    objects = VGroup(
        channel, label, subject, arrow
    )

    scene.play(
        FadeIn(objects),
        run_time=duration * 0.15
    )

    moving_markers(
        scene,
        start,
        end,
        color,
        duration * 0.70
    )

    scene.wait(duration * 0.10)

    scene.play(
        FadeOut(objects),
        run_time=duration * 0.05
    )


def render_compiled_mechanism(scene):

    candidate = compile_mechanism_scene(
        scene.scene_data,
        scene.package
    )

    if not candidate:
        return False

    primitives = candidate["primitives"]

    duration = float(scene.target_duration)

    if not primitives or duration < 6:
        return False

    per_item = (
        duration - 1.0
    ) / len(primitives)

    if per_item < 3:
        return False

    # Validate all primitives before rendering.

    for item in primitives:

        kind = item["primitive"]

        if kind == "energy_transfer":

            if not item.get("destination"):
                return False

        elif kind in {
            "material_or_entity_flow",
            "electrical_flow"
        }:

            if not item.get("through"):
                return False

        else:
            return False

    title = fitted_label(
        candidate["title"],
        size=32,
        width=3.8
    ).move_to(UP * 2.9)

    note = fitted_label(
        "Illustrative mechanism",
        size=19
    ).move_to(DOWN * 2.9)

    scene.play(
        FadeIn(title),
        FadeIn(note),
        run_time=0.5
    )

    for item in primitives:

        if item["primitive"] == "energy_transfer":

            animate_energy(
                scene, item, per_item
            )

        else:

            animate_flow(
                scene, item, per_item
            )

    scene.play(
        FadeOut(title),
        FadeOut(note),
        run_time=0.5
    )

    print(
        "[MECHANISM_RENDERED]",
        candidate["scene_number"],
        flush=True
    )

    return True
