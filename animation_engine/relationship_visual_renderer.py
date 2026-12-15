
from manim import *

from stem_engine.relationship_visual_compiler import (
    compile_relationships
)


def fitted_label(value, width=2.8, size=27):

    label = Text(str(value), font_size=size)

    if label.width > width:
        label.scale_to_fit_width(width)

    return label


def component(value, color):

    label = fitted_label(value)

    shape = RoundedRectangle(
        width=3.1,
        height=0.72,
        corner_radius=0.12,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.12
    )

    label.move_to(shape)

    return VGroup(shape, label)


def render_relationship_visual(scene):

    relationships = compile_relationships(
        scene.package,
        scene.scene_data
    )

    duration = float(scene.target_duration)

    if not relationships or duration < 7:
        return False

    # Keep enough time for each relationship.
    relationships = relationships[
        :max(1, min(2, int(duration / 7)))
    ]

    title = fitted_label(
        scene.scene_data.get(
            "scene_title", "Concept relationships"
        ),
        width=3.9,
        size=32
    ).move_to(UP * 3.1)

    note = Text(
        "Illustrative relationship diagram",
        font_size=18,
        color=GREY_B
    )

    if note.width > 3.8:
        note.scale_to_fit_width(3.8)

    note.move_to(DOWN * 3.2)

    scene.play(
        FadeIn(title),
        FadeIn(note),
        run_time=0.5
    )

    budget = (
        duration - 1.2
    ) / len(relationships)

    for relation in relationships:

        subject = component(
            relation["subject"], BLUE
        ).move_to(UP * 1.6)

        obj = component(
            relation["object"], TEAL
        ).move_to(ORIGIN)

        first_arrow = Arrow(
            subject.get_bottom(),
            obj.get_top(),
            buff=0.08,
            color=YELLOW,
            stroke_width=4
        )

        action = fitted_label(
            relation["action"],
            width=1.5,
            size=22
        ).next_to(first_arrow, RIGHT, buff=0.12)

        if action.get_right()[0] > 2.05:
            action.shift(
                LEFT * (
                    action.get_right()[0] - 2.05
                )
            )

        diagram = VGroup(
            subject, obj, first_arrow, action
        )

        arrows = [first_arrow]

        if relation.get("destination"):

            target = component(
                relation["destination"], GREEN
            ).move_to(DOWN * 1.6)

            # Preserve the direction of "from".
            if relation["preposition"] == "from":

                second_arrow = Arrow(
                    target.get_top(),
                    obj.get_bottom(),
                    buff=0.08,
                    color=YELLOW
                )

            else:

                second_arrow = Arrow(
                    obj.get_bottom(),
                    target.get_top(),
                    buff=0.08,
                    color=YELLOW
                )

            direction = fitted_label(
                relation["preposition"],
                width=1.1,
                size=20
            ).next_to(
                second_arrow, RIGHT, buff=0.12
            )

            diagram.add(
                target, second_arrow, direction
            )

            arrows.append(second_arrow)

        scene.play(
            FadeIn(diagram),
            run_time=0.6
        )

        for arrow in arrows:

            marker = Dot(
                arrow.get_start(),
                radius=0.065,
                color=YELLOW
            )

            scene.add(marker)

            scene.play(
                MoveAlongPath(marker, arrow),
                run_time=0.8
            )

            scene.remove(marker)

        scene.play(
            Indicate(obj),
            run_time=0.5
        )

        scene.wait(
            max(
                0.1,
                budget - 1.5 - 0.8 * len(arrows)
            )
        )

        scene.play(
            FadeOut(diagram),
            run_time=0.4
        )

    print(
        "[RELATIONSHIP_DIAGRAM_RENDERED]",
        scene.scene_data.get("scene_number"),
        len(relationships)
    )

    return True
