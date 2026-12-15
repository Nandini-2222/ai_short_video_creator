
from manim import *

from stem_engine.algorithm_trace_engine import (
    select_algorithm,
    sorting_trace,
    shortest_path_trace
)


def render_algorithm_trace(scene):

    model = select_algorithm(
        scene.package,
        scene.scene_data
    )

    duration = float(scene.target_duration)

    if not model or duration < 8:
        return False

    if model == "dijkstra":
        return render_shortest_path(scene)

    return render_sorting(scene, model)


def render_sorting(scene, model):

    values = [5, 2, 4, 1]

    steps = sorting_trace(values, model)

    title = model.replace("_", " ").title()

    scene.create_header(title)

    cells = VGroup()

    for value in values:

        square = Square(
            side_length=0.8,
            color=BLUE_B,
            fill_opacity=0.15
        )

        number = Text(
            str(value),
            font_size=32
        ).move_to(square)

        cells.add(VGroup(square, number))

    cells.arrange(RIGHT, buff=0.12)

    caption = Text(
        "Initial array",
        font_size=25
    )

    note = Text(
        "Illustrative example",
        font_size=20,
        color=GREY
    )

    group = VGroup(
        cells, caption, note
    ).arrange(DOWN, buff=0.65)

    scene.fit_content_to_safe_area(group)

    positions = [
        cell.get_center().copy()
        for cell in cells
    ]

    current = values.copy()
    objects = list(cells)

    scene.play(
        FadeIn(group),
        run_time=0.5
    )

    remaining = (
        scene.target_duration
        - scene.renderer.time
        - 0.3
    )

    slot = remaining / max(1, len(steps)-1)

    for step in steps[1:]:

        target = step["values"]
        active = step["active"]

        new_caption = Text(
            step["label"],
            font_size=25
        )

        if new_caption.width > group.width:
            new_caption.scale_to_fit_width(
                group.width
            )

        new_caption.move_to(caption)

        available = list(
            zip(current, objects)
        )

        reordered = []

        for value in target:

            index = next(
                i for i, item in enumerate(available)
                if item[0] == value
            )

            _, obj = available.pop(index)
            reordered.append(obj)

        animations = []

        for i, obj in enumerate(reordered):

            color = (
                GREEN if step["label"] == "Sorted array"
                else YELLOW if i in active
                else BLUE_B
            )

            animations.append(
                obj.animate.move_to(
                    positions[i]
                ).set_color(color)
            )

        scene.play(
            *animations,
            Transform(caption, new_caption),
            run_time=slot * 0.7
        )

        scene.wait(slot * 0.3)

        objects = reordered
        current = target.copy()

    print(
        "[ALGORITHM_TRACE_RENDERED]",
        model,
        len(steps)
    )

    return True


def render_shortest_path(scene):

    graph, steps = shortest_path_trace()

    scene.create_header("Dijkstra's algorithm")

    positions = {
        "A": UP * 1.7,
        "B": LEFT * 1.4,
        "C": RIGHT * 1.4,
        "D": DOWN * 1.7
    }

    nodes = {}
    labels = {}
    edges = VGroup()
    seen = set()

    for source, neighbors in graph.items():

        for target, weight in neighbors.items():

            key = tuple(sorted((source, target)))

            if key in seen:
                continue

            seen.add(key)

            line = Line(
                positions[source],
                positions[target],
                buff=0.34,
                color=GREY
            )

            weight_label = Text(
                str(weight),
                font_size=22,
                color=YELLOW
            ).move_to(line.get_center())

            weight_label.add_background_rectangle(
                color=BLACK,
                opacity=0.9
            )

            edges.add(line, weight_label)

    for name, position in positions.items():

        circle = Circle(
            radius=0.34,
            color=BLUE_B,
            fill_opacity=0.2
        ).move_to(position)

        label = Text(
            name,
            font_size=26
        ).move_to(circle)

        nodes[name] = VGroup(circle, label)

        labels[name] = Text(
            "0" if name == "A" else "INF",
            font_size=21,
            color=TEAL
        ).next_to(circle, DOWN, buff=0.12)

    diagram = VGroup(
        edges,
        *nodes.values(),
        *labels.values()
    )

    caption = Text(
        "Start from A",
        font_size=25
    )

    note = Text(
        "Illustrative weighted graph",
        font_size=19,
        color=GREY
    )

    group = VGroup(
        diagram, caption, note
    ).arrange(DOWN, buff=0.4)

    scene.fit_content_to_safe_area(group)

    scene.play(
        FadeIn(group),
        run_time=0.5
    )

    slot = (
        scene.target_duration
        - scene.renderer.time
        - 0.3
    ) / len(steps)

    for step in steps:

        active = step["active"]

        new_caption = Text(
            "Visit " + active,
            font_size=25
        ).move_to(caption)

        animations = [
            Transform(caption, new_caption)
        ]

        for name, node in nodes.items():

            color = (
                YELLOW if name == active
                else GREEN if name in step["visited"]
                else BLUE_B
            )

            animations.append(
                node[0].animate.set_color(color)
            )

            distance = step["distances"][name]

            value = (
                "INF"
                if distance == float("inf")
                else str(distance)
            )

            label = Text(
                value,
                font_size=21,
                color=TEAL
            ).move_to(labels[name])

            animations.append(
                Transform(labels[name], label)
            )

        scene.play(
            *animations,
            run_time=slot * 0.65
        )

        scene.wait(slot * 0.35)

    print(
        "[ALGORITHM_TRACE_RENDERED]",
        "dijkstra",
        len(steps)
    )

    return True
