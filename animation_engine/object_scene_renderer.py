
from manim import *

from animation_engine.reusable_visual_objects import (
    fitted_text,
    make_plant,
    make_leaf,
    make_sun,
    animate_transfer
)

from stem_engine.visual_object_selector import (
    select_visual_objects
)


def render_object_scene(scene):

    model = select_visual_objects(
        scene.package,
        scene.scene_data
    )

    duration = float(
        scene.target_duration
    )

    if not model or duration < 7:
        return False

    actions = model["actions"]

    # Keep each animation readable.
    # Unselected actions remain in narration.

    actions = actions[
        :max(1, min(3, int((duration - 2) / 3)))
    ]

    title = fitted_text(
        scene.scene_data.get(
            "scene_title",
            "Biological process"
        ),
        width=3.9,
        size=32
    ).move_to(UP * 3.15)

    plant = make_plant().scale(0.85)

    plant.move_to(ORIGIN)

    footer = fitted_text(
        "Illustrative biological model",
        width=3.8,
        size=18
    ).move_to(DOWN * 3.25)

    scene.play(
        FadeIn(title),
        FadeIn(plant),
        FadeIn(footer),
        run_time=0.7
    )

    budget = (
        duration - 1.3
    ) / len(actions)

    for action in actions:

        extras = VGroup()

        if action == "light_input":

            sun = make_sun().move_to(
                LEFT * 1.4 + UP * 2.1
            )

            extras.add(sun)

            caption = "Light energy absorbed"

            start = sun.get_bottom()
            end = LEFT * 0.5 + UP * 0.8

            color = YELLOW

        elif action == "water_input":

            caption = "Water enters through roots"

            start = LEFT * 1.6 + DOWN * 1.9
            end = DOWN * 1.35

            color = BLUE

        elif action == "carbon_input":

            caption = "Carbon dioxide enters leaves"

            start = RIGHT * 1.85 + UP * 0.8
            end = RIGHT * 0.45 + UP * 0.4

            color = TEAL

        elif action == "oxygen_output":

            caption = "Oxygen released"

            start = RIGHT * 0.45 + UP * 0.4
            end = RIGHT * 1.85 + UP * 1.2

            color = GREEN

        elif action == "water_vapor_output":

            caption = "Water vapor leaves the plant"

            start = RIGHT * 0.45 + UP * 0.4
            end = RIGHT * 1.8 + UP * 1.5

            color = BLUE

        elif action == "water_splitting":

            caption = "Light-driven water splitting"

            # This is an illustrative leaf-level
            # highlight, not a molecular simulation.

            leaf = make_leaf().scale(1.15)

            leaf.move_to(
                UP * 1.9
            )

            extras.add(leaf)

            start = LEFT * 0.9 + UP * 1.9
            end = UP * 1.9

            color = BLUE

        else:

            caption = "Sugars are produced"

            # Highlight production without
            # inventing a transport destination.

            leaf = make_leaf().scale(1.15)

            leaf.move_to(UP * 1.9)

            extras.add(leaf)

            start = LEFT * 0.9 + UP * 1.9
            end = UP * 1.9

            color = YELLOW

        label = fitted_text(
            caption,
            width=3.8,
            size=25
        ).move_to(DOWN * 2.65)

        scene.play(
            FadeIn(label),
            FadeIn(extras),
            run_time=0.3
        )

        if action in (
            "water_splitting",
            "sugar_production"
        ):

            scene.play(
                Indicate(
                    extras,
                    color=color
                ),
                run_time=0.9
            )

            scene.wait(
                max(0.1, budget - 1.5)
            )

        else:

            animate_transfer(
                scene,
                start,
                end,
                color,
                duration=max(
                    0.8,
                    budget - 0.8
                )
            )

        scene.play(
            FadeOut(label),
            FadeOut(extras),
            run_time=0.3
        )

    print(
        "[VISUAL_OBJECT_RENDERED]",
        scene.scene_data.get("scene_number"),
        actions
    )

    return True
