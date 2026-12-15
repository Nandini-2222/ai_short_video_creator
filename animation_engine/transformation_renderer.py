
from manim import *

from stem_engine.generalized_visual_compiler import (
    compile_scene
)


def fitted_text(value, size=25, width=3.6):

    item = Text(
        str(value),
        font_size=size
    )

    if item.width > width:
        item.scale_to_fit_width(width)

    return item


def make_card(label, color, width=3.5):

    shape = RoundedRectangle(
        width=width,
        height=0.85,
        corner_radius=0.15,
        stroke_color=color,
        fill_color=color,
        fill_opacity=0.18
    )

    text = fitted_text(
        label,
        size=24,
        width=width - 0.3
    )

    text.move_to(shape)

    return VGroup(shape, text)


def number_group(values, color):

    items = VGroup()

    for value in values:

        square = RoundedRectangle(
            width=0.57,
            height=0.57,
            corner_radius=0.07,
            stroke_color=color,
            fill_color=color,
            fill_opacity=0.35
        )

        label = Text(
            str(value),
            font_size=23
        ).move_to(square)

        items.add(
            VGroup(square, label)
        )

    items.arrange(
        RIGHT,
        buff=0.08
    )

    return items


def animate_split(scene, item, duration):

    # A computed illustrative example,
    # not numbers extracted from narration.

    values = [8, 3, 6, 2]

    middle = len(values) // 2

    left_values = values[:middle]
    right_values = values[middle:]

    assert left_values + right_values == values

    title = fitted_text(
        item["input"].capitalize()
    ).move_to(UP * 1.6)

    note = fitted_text(
        "Illustrative example",
        size=18
    ).move_to(UP * 2.25)

    array = number_group(
        values, BLUE
    ).move_to(UP * 0.65)

    left = number_group(
        left_values, TEAL
    ).move_to(
        DOWN * 1.1 + LEFT * 0.95
    )

    right = number_group(
        right_values, PURPLE
    ).move_to(
        DOWN * 1.1 + RIGHT * 0.95
    )

    label = fitted_text(
        item["output"].capitalize(),
        size=21
    ).move_to(DOWN * 2.1)

    scene.play(
        FadeIn(note),
        FadeIn(title),
        FadeIn(array),
        run_time=duration * 0.18
    )

    scene.play(
        ReplacementTransform(
            array,
            VGroup(left, right)
        ),
        run_time=duration * 0.35
    )

    scene.play(
        FadeIn(label),
        run_time=duration * 0.12
    )

    scene.wait(duration * 0.25)

    scene.play(
        FadeOut(
            VGroup(note, title, left, right, label)
        ),
        run_time=duration * 0.10
    )


def animate_combine(scene, item, duration):

    # Deterministic merge of two sorted lists.

    first = [3, 8]
    second = [2, 6]

    merged = []

    i = j = 0

    while i < len(first) and j < len(second):

        if first[i] <= second[j]:

            merged.append(first[i])
            i += 1

        else:

            merged.append(second[j])
            j += 1

    merged.extend(first[i:])
    merged.extend(second[j:])

    assert merged == sorted(first + second)

    note = fitted_text(
        "Illustrative example",
        size=18
    ).move_to(UP * 2.25)

    title = fitted_text(
        "Two sorted groups"
    ).move_to(UP * 1.6)

    left = number_group(
        first, TEAL
    ).move_to(
        UP * 0.65 + LEFT * 0.95
    )

    right = number_group(
        second, PURPLE
    ).move_to(
        UP * 0.65 + RIGHT * 0.95
    )

    output = number_group(
        merged, BLUE
    ).move_to(DOWN * 1.0)

    label = fitted_text(
        "Merged sorted array"
    ).move_to(DOWN * 2.0)

    scene.play(
        FadeIn(note),
        FadeIn(title),
        FadeIn(left),
        FadeIn(right),
        run_time=duration * 0.18
    )

    scene.play(
        ReplacementTransform(
            VGroup(left, right),
            output
        ),
        run_time=duration * 0.35
    )

    scene.play(
        FadeIn(label),
        run_time=duration * 0.12
    )

    scene.wait(duration * 0.25)

    scene.play(
        FadeOut(
            VGroup(note, title, output, label)
        ),
        run_time=duration * 0.10
    )


def animate_transformation(scene, item, duration):

    start = make_card(
        item["input"].capitalize(),
        BLUE
    ).move_to(UP * 1.15)

    end = make_card(
        item["output"].capitalize(),
        TEAL
    ).move_to(DOWN * 1.15)

    arrow = Arrow(
        start.get_bottom(),
        end.get_top(),
        buff=0.15,
        color=YELLOW
    )

    actor = fitted_text(
        item.get("actor") or "Transformation",
        size=22
    ).move_to(UP * 2.35)

    marker = Dot(
        arrow.get_start(),
        color=YELLOW,
        radius=0.07
    )

    scene.play(
        FadeIn(start),
        FadeIn(actor),
        run_time=duration * 0.18
    )

    scene.play(
        GrowArrow(arrow),
        run_time=duration * 0.17
    )

    scene.add(marker)

    scene.play(
        marker.animate.move_to(
            arrow.get_end()
        ),
        run_time=duration * 0.25
    )

    scene.play(
        FadeIn(end),
        run_time=duration * 0.15
    )

    scene.wait(duration * 0.15)

    scene.play(
        FadeOut(
            VGroup(start, end, actor, arrow, marker)
        ),
        run_time=duration * 0.10
    )


def render_compiled_transformation(scene):

    candidate = compile_scene(
        scene.scene_data,
        scene.package
    )

    if not candidate:
        return False

    items = candidate["transformations"]

    duration = float(scene.target_duration)

    if not items or duration < 6:
        return False

    per_item = duration / len(items)

    if per_item < 3:
        return False

    # Only use numeric array illustrations when
    # the narration explicitly describes arrays.

    for item in items:

        if item["primitive"] in ("split", "combine"):

            if "array" not in (
                item["source_narration"].casefold()
            ):
                return False

    title = fitted_text(
        candidate.get("title") or "Explanation",
        size=28
    ).move_to(UP * 3.25)

    scene.add(title)

    for item in items:

        primitive = item["primitive"]

        if primitive == "split":

            animate_split(
                scene, item, per_item
            )

        elif primitive == "combine":

            animate_combine(
                scene, item, per_item
            )

        elif primitive == "sort":

            animate_sort(
                scene, item, per_item
            )

        else:

            animate_transformation(
                scene, item, per_item
            )

    scene.remove(title)

    print(
        "[COMPILED TRANSFORMATION]",
        candidate["scene_number"],
        "| Review required"
    )

    return True



# PHASE21A14_SORTING_ANIMATION

def animate_sort(scene, item, duration):

    values = [8, 3, 6, 2]

    ordered = sorted(values)

    assert ordered == [2, 3, 6, 8]

    note = fitted_text(
        "Illustrative sorting example",
        size=18
    ).move_to(UP * 2.25)

    title = fitted_text(
        "Unsorted elements",
        size=25
    ).move_to(UP * 1.55)

    array = number_group(
        values, BLUE
    ).move_to(UP * 0.5)

    result = number_group(
        ordered, GREEN
    ).move_to(DOWN * 1.0)

    output_label = fitted_text(
        "Sorted elements",
        size=24
    ).move_to(DOWN * 2.0)

    scene.play(
        FadeIn(note),
        FadeIn(title),
        FadeIn(array),
        run_time=duration * 0.20
    )

    scene.play(
        TransformFromCopy(array, result),
        run_time=duration * 0.40
    )

    scene.play(
        FadeIn(output_label),
        run_time=duration * 0.10
    )

    scene.wait(duration * 0.20)

    scene.play(
        FadeOut(
            VGroup(
                note, title, array,
                result, output_label
            )
        ),
        run_time=duration * 0.10
    )
