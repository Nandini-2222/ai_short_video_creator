import numpy as np

from manim import (
    VGroup,
    Circle,
    Line,
    Text,
    VMobject,
)

from stem_engine.scientific_rules import (
    validate_dna_sequence,
    complementary_dna,
)


BASE_COLORS = {
    "A": "#22C55E",
    "T": "#F97316",
    "C": "#60A5FA",
    "G": "#E879F9",
}


def create_nucleotide(
    base="A",
    radius=0.14,
):

    base = validate_dna_sequence(base)

    if len(base) != 1:
        raise ValueError("One nucleotide required.")

    body = Circle(
        radius=radius,
        color=BASE_COLORS[base],
        fill_color=BASE_COLORS[base],
        fill_opacity=0.85,
    )

    label = Text(
        base,
        font_size=16,
        color="#FFFFFF",
    )

    label.scale_to_fit_width(radius)

    label.move_to(body)

    return {
        "group": VGroup(body, label),
        "body": body,
        "label": label,
    }


def create_dna_strand(
    sequence="ATCGAT",
    side="left",
    spacing=0.38,
):

    sequence = validate_dna_sequence(sequence)

    if side not in ("left", "right"):
        raise ValueError("Invalid strand side.")

    x = -0.65 if side == "left" else 0.65

    points = [
        np.array([
            x,
            ((len(sequence) - 1) / 2 - i) * spacing,
            0,
        ])
        for i in range(len(sequence))
    ]

    backbone = VGroup()

    for start, end in zip(points, points[1:]):

        backbone.add(
            Line(
                start,
                end,
                color="#CBD5E1",
                stroke_width=5,
            )
        )

    bases = VGroup()

    for base, point in zip(sequence, points):

        nucleotide = create_nucleotide(base)["group"]

        nucleotide.move_to(point)

        bases.add(nucleotide)

    group = VGroup(backbone, bases)

    return {
        "group": group,
        "backbone": backbone,
        "bases": bases,
    }


def create_dna_ladder(
    sequence="ATCGAT",
    spacing=0.38,
):

    sequence = validate_dna_sequence(sequence)

    left = create_dna_strand(
        sequence,
        side="left",
        spacing=spacing,
    )

    right = create_dna_strand(
        complementary_dna(sequence),
        side="right",
        spacing=spacing,
    )

    bonds = VGroup()

    for first, second in zip(
        left["bases"],
        right["bases"],
    ):

        bonds.add(
            Line(
                first.get_center(),
                second.get_center(),
                color="#94A3B8",
                stroke_width=2,
            )
        )

    group = VGroup(
        bonds,
        left["group"],
        right["group"],
    )

    return {
        "group": group,
        "left_strand": left["group"],
        "right_strand": right["group"],
        "left_bases": left["bases"],
        "right_bases": right["bases"],
        "bonds": bonds,
    }


def create_dna_helix(
    sequence="ATCGATCG",
    height=2.8,
    radius=0.65,
):

    sequence = validate_dna_sequence(sequence)

    t = np.linspace(0, 2 * np.pi, 100)

    left_points = [
        np.array([
            radius * np.sin(value),
            height * (0.5 - value / (2 * np.pi)),
            0,
        ])
        for value in t
    ]

    right_points = [
        np.array([
            -radius * np.sin(value),
            height * (0.5 - value / (2 * np.pi)),
            0,
        ])
        for value in t
    ]

    left = VMobject(
        color="#60A5FA",
        stroke_width=5,
    )

    right = VMobject(
        color="#F97316",
        stroke_width=5,
    )

    left.set_points_smoothly(left_points)
    right.set_points_smoothly(right_points)

    bonds = VGroup()
    bases = VGroup()

    complement = complementary_dna(sequence)

    for i, (first, second) in enumerate(
        zip(sequence, complement)
    ):

        fraction = (i + 0.5) / len(sequence)

        angle = fraction * 2 * np.pi

        y = height * (0.5 - fraction)

        x = radius * np.sin(angle)

        start = np.array([x, y, 0])
        end = np.array([-x, y, 0])

        bonds.add(
            Line(
                start,
                end,
                color="#94A3B8",
                stroke_width=2,
            )
        )

        for base, position in (
            (first, start),
            (second, end),
        ):

            dot = Circle(
                radius=0.055,
                color=BASE_COLORS[base],
                fill_opacity=1,
            )

            dot.move_to(position)

            bases.add(dot)

    group = VGroup(
        bonds,
        left,
        right,
        bases,
    )

    return {
        "group": group,
        "left_strand": left,
        "right_strand": right,
        "bonds": bonds,
        "bases": bases,
    }