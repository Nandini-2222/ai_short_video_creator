
"""Bounded, reusable composite visual animation engine."""

import math

from manim import (
    Scene, Text, VGroup, FadeIn, FadeOut,
    ReplacementTransform, LaggedStart,
    Indicate, Create, WHITE, YELLOW,
    UP, DOWN, config
)

from animation_engine.composite_visuals import (
    build_composite
)


def validate_composite_motion(plan):

    if not isinstance(plan, dict):
        raise ValueError("Invalid motion plan")

    if set(plan) != {"duration", "stages"}:
        raise ValueError("Invalid motion plan fields")

    duration = plan["duration"]

    if (
        type(duration) not in (int, float)
        or not math.isfinite(duration)
        or not 6 <= duration <= 60
    ):
        raise ValueError("Invalid duration")

    stages = plan["stages"]

    if not isinstance(stages, list):
        raise ValueError("Invalid stages")

    if not 2 <= len(stages) <= 6:
        raise ValueError("Unsupported stage count")

    for index, stage in enumerate(stages):

        if not isinstance(stage, dict):
            raise ValueError("Invalid stage")

        if set(stage) != {
            "title", "visual", "transition"
        }:
            raise ValueError("Invalid stage fields")

        title = stage["title"]

        if (
            not isinstance(title, str)
            or not title.strip()
            or len(title) > 60
        ):
            raise ValueError("Invalid stage title")

        transition = stage["transition"]

        if transition not in (
            "build", "transform", "replace"
        ):
            raise ValueError("Unsupported transition")

        if index == 0 and transition != "build":
            raise ValueError("First stage must build")

        build_composite(stage["visual"])

    return True


def stage_schedule(plan):

    validate_composite_motion(plan)

    duration = float(plan["duration"])
    count = len(plan["stages"])

    step = duration / count

    schedule = []

    for index in range(count):

        schedule.append({
            "start": index * step,
            "animation": step * .65,
            "hold": step * .35
        })

    return schedule


def make_stage_title(value):

    title = Text(
        value,
        font_size=60,
        color=WHITE
    )

    max_width = config.frame_width * .88
    max_height = config.frame_height * .085

    if title.width > max_width:
        title.scale_to_fit_width(max_width)

    if title.height > max_height:
        title.scale_to_fit_height(max_height)

    title.move_to(
        UP * config.frame_height * .34
    )

    return title


def position_visual(visual):

    target_width = config.frame_width * .86
    target_height = config.frame_height * .52

    if visual.width <= 0 or visual.height <= 0:
        raise ValueError("Invalid visual dimensions")

    width_scale = target_width / visual.width
    height_scale = target_height / visual.height

    scale_factor = min(
        width_scale,
        height_scale
    )

    visual.scale(scale_factor)

    visual.move_to(
        DOWN * config.frame_height * .04
    )

    return visual


def progressive_animation(visual, kind):

    if kind == "sequence":

        return LaggedStart(
            *[FadeIn(item) for item in visual],
            lag_ratio=.22
        )

    if kind == "chain":

        edges, nodes = visual

        animations = [FadeIn(nodes[0])]

        for index in range(1, len(nodes)):

            animations.append(
                Create(edges[index - 1])
            )

            animations.append(
                FadeIn(nodes[index])
            )

        return LaggedStart(
            *animations,
            lag_ratio=.25
        )

    if kind == "tree":

        edges, parent, leaves = visual

        animations = [FadeIn(parent)]

        for index, leaf in enumerate(leaves):

            animations.append(Create(edges[index]))
            animations.append(FadeIn(leaf))

        return LaggedStart(
            *animations,
            lag_ratio=.25
        )

    raise ValueError("Unsupported visual kind")


def render_composite_motion(scene, plan):

    schedule = stage_schedule(plan)

    previous_visual = None
    previous_title = None

    for index, stage in enumerate(plan["stages"]):

        timing = schedule[index]

        visual = position_visual(
            build_composite(stage["visual"])
        )

        title = make_stage_title(stage["title"])

        animation_time = timing["animation"]
        hold_time = timing["hold"]

        transition = stage["transition"]

        if previous_visual is None:

            scene.play(
                FadeIn(title),
                progressive_animation(
                    visual,
                    stage["visual"]["kind"]
                ),
                run_time=animation_time
            )

        elif transition == "transform":

            scene.play(
                ReplacementTransform(
                    previous_visual, visual
                ),
                ReplacementTransform(
                    previous_title, title
                ),
                run_time=animation_time
            )

        else:

            scene.play(
                FadeOut(previous_visual),
                ReplacementTransform(
                    previous_title, title
                ),
                run_time=animation_time * .25
            )

            scene.play(
                progressive_animation(
                    visual,
                    stage["visual"]["kind"]
                ),
                run_time=animation_time * .75
            )

        scene.play(
            Indicate(visual, color=YELLOW),
            run_time=hold_time * .45
        )

        scene.wait(hold_time * .55)

        previous_visual = visual
        previous_title = title


class CompositeMotionDemo(Scene):

    def construct(self):

        import json
        import os
        from pathlib import Path

        path = Path(
            os.environ["STEM_COMPOSITE_PLAN"]
        )

        plan = json.loads(
            path.read_text(encoding="utf-8-sig")
        )

        render_composite_motion(self, plan)
