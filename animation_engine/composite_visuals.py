
"""Reusable composite STEM visual primitives."""

from manim import (
    VGroup, Text, RoundedRectangle, Circle,
    Line, BLUE, GREEN, WHITE, YELLOW,
    RIGHT, DOWN, config
)


def validate_elements(elements, maximum=10):

    if not isinstance(elements, list):
        raise ValueError("Elements must be a list")

    if not 1 <= len(elements) <= maximum:
        raise ValueError("Unsupported element count")

    for item in elements:

        if not isinstance(item, str):
            raise ValueError("Invalid element")

        if not item.strip() or len(item) > 40:
            raise ValueError("Invalid element label")

    return True


def fit_visual(group):

    max_width = config.frame_width * .82
    max_height = config.frame_height * .65

    if group.width > max_width:
        group.scale_to_fit_width(max_width)

    if group.height > max_height:
        group.scale_to_fit_height(max_height)

    return group


def make_sequence(elements):

    validate_elements(elements)

    group = VGroup()

    for element in elements:

        text = Text(element, font_size=42, color=WHITE)

        if text.width > 1.6:
            text.scale_to_fit_width(1.6)

        box = RoundedRectangle(
            width=max(.85, text.width + .45),
            height=.85,
            corner_radius=.10
        )

        box.set_stroke(BLUE, width=2)
        box.set_fill(BLUE, opacity=.18)

        text.move_to(box)

        group.add(VGroup(box, text))

    group.arrange(RIGHT, buff=.15)

    return fit_visual(group)


def make_chain(elements):

    validate_elements(elements)

    nodes = VGroup()

    colors = [BLUE, GREEN, YELLOW]

    for index, element in enumerate(elements):

        circle = Circle(radius=.36)

        color = colors[index % len(colors)]

        circle.set_stroke(color, width=3)
        circle.set_fill(color, opacity=.25)

        text = Text(element, font_size=36, color=WHITE)

        if text.width > .55:
            text.scale_to_fit_width(.55)

        if text.height > .40:
            text.scale_to_fit_height(.40)

        text.move_to(circle)

        nodes.add(VGroup(circle, text))

    nodes.arrange(RIGHT, buff=.28)

    edges = VGroup()

    for index in range(len(nodes) - 1):

        edges.add(
            Line(
                nodes[index].get_right(),
                nodes[index + 1].get_left(),
                color=WHITE,
                stroke_width=3
            )
        )

    return fit_visual(VGroup(edges, nodes))


def make_tree(root, children):

    validate_elements([root])
    validate_elements(children, maximum=5)

    parent = make_sequence([root])
    leaves = make_sequence(children)

    leaves.next_to(parent, DOWN, buff=.85)

    edges = VGroup()

    for child in leaves:

        edges.add(
            Line(
                parent.get_bottom(),
                child.get_top(),
                color=WHITE,
                stroke_width=2
            )
        )

    return fit_visual(VGroup(edges, parent, leaves))


def build_composite(spec):

    if not isinstance(spec, dict):
        raise ValueError("Invalid composite specification")

    kind = spec.get("kind")

    if kind == "sequence":

        if set(spec) != {"kind", "elements"}:
            raise ValueError("Invalid sequence fields")

        return make_sequence(spec["elements"])

    if kind == "chain":

        if set(spec) != {"kind", "elements"}:
            raise ValueError("Invalid chain fields")

        return make_chain(spec["elements"])

    if kind == "tree":

        if set(spec) != {"kind", "root", "children"}:
            raise ValueError("Invalid tree fields")

        return make_tree(spec["root"], spec["children"])

    raise ValueError("Unsupported composite primitive")
