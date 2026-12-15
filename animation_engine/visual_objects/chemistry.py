
"""
Reusable Chemistry Visual Objects.

Provides programmatically generated visual objects
for educational chemistry animations.
"""

import math

from manim import (
    Circle,
    Dot,
    Line,
    Text,
    VGroup,
    BLUE,
    RED,
    WHITE,
    GREY,
    YELLOW,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    ORIGIN,
)


# Common molecular visualization colors.

ELEMENT_COLORS = {
    "H": "#E2E8F0",
    "C": "#64748B",
    "N": "#3B82F6",
    "O": "#EF4444",
    "F": "#22C55E",
    "Cl": "#22C55E",
    "Na": "#A78BFA",
    "Mg": "#84CC16",
    "S": "#FACC15",
    "P": "#F97316",
    "K": "#9333EA",
    "Ca": "#65A30D",
    "Fe": "#B45309",
}


def validate_positive(name, value):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):

        raise ValueError(
            f"{name} must be a positive finite number."
        )

    return float(value)


# ==========================================
# 1. ATOM
# ==========================================

def create_atom(
    symbol="C",
    radius=0.35,
    color=None,
):

    radius = validate_positive(
        "radius", radius
    )

    if (
        not isinstance(symbol, str)
        or symbol not in ELEMENT_COLORS
    ):

        raise ValueError(
            f"Unsupported element: {symbol}"
        )

    if color is None:

        color = ELEMENT_COLORS[symbol]

    body = Circle(
        radius=radius,
        stroke_color=color,
        stroke_width=2,
        fill_color=color,
        fill_opacity=1,
    )

    text_color = (
        "#101827"
        if symbol == "H"
        else WHITE
    )

    label = Text(
        symbol,
        font_size=28,
        color=text_color,
    )

    if label.width > radius * 1.4:

        label.scale_to_fit_width(
            radius * 1.4
        )

    if label.height > radius * 1.2:

        label.scale_to_fit_height(
            radius * 1.2
        )

    label.move_to(body)

    return {
        "group": VGroup(body, label),
        "body": body,
        "label": label,
    }


# ==========================================
# 2. ELECTRON
# ==========================================

def create_electron(
    radius=0.12,
    color=BLUE,
    show_charge=True,
):

    radius = validate_positive(
        "radius", radius
    )

    particle = Dot(
        radius=radius,
        color=color,
    )

    if not show_charge:

        return VGroup(particle)

    charge = Text(
        "−",
        font_size=18,
        color=WHITE,
    )

    charge.scale_to_fit_width(
        radius * 0.9
    )

    charge.move_to(particle)

    return VGroup(
        particle,
        charge,
    )


# ==========================================
# 3. PROTON
# ==========================================

def create_proton(
    radius=0.18,
    color=RED,
):

    radius = validate_positive(
        "radius", radius
    )

    particle = Dot(
        radius=radius,
        color=color,
    )

    charge = Text(
        "+",
        font_size=20,
        color=WHITE,
    )

    charge.scale_to_fit_width(
        radius * 0.9
    )

    charge.move_to(particle)

    return VGroup(
        particle,
        charge,
    )


# ==========================================
# 4. NEUTRON
# ==========================================

def create_neutron(
    radius=0.18,
    color=GREY,
):

    radius = validate_positive(
        "radius", radius
    )

    particle = Dot(
        radius=radius,
        color=color,
    )

    label = Text(
        "0",
        font_size=18,
        color=WHITE,
    )

    label.scale_to_fit_height(
        radius
    )

    label.move_to(particle)

    return VGroup(
        particle,
        label,
    )


# ==========================================
# 5. CHEMICAL BOND
# ==========================================

def create_chemical_bond(
    length=0.8,
    bond_order=1,
    color=GREY,
):

    length = validate_positive(
        "length", length
    )

    if (
        isinstance(bond_order, bool)
        or not isinstance(bond_order, int)
        or bond_order not in (1, 2, 3)
    ):

        raise ValueError(
            "Bond order must be 1, 2 or 3."
        )

    bonds = VGroup()

    spacing = 0.09

    for index in range(bond_order):

        offset = (
            index - (bond_order - 1) / 2
        ) * spacing

        line = Line(
            LEFT * length / 2 + UP * offset,
            RIGHT * length / 2 + UP * offset,
            color=color,
            stroke_width=5,
        )

        bonds.add(line)

    return bonds


# ==========================================
# 6. ELECTRON SHELL
# ==========================================

def create_electron_shell(
    radius=0.85,
    electron_count=2,
    color=GREY,
):

    radius = validate_positive(
        "radius", radius
    )

    if (
        isinstance(electron_count, bool)
        or not isinstance(electron_count, int)
        or not 0 <= electron_count <= 32
    ):

        raise ValueError(
            "Electron count must be between 0 and 32."
        )

    shell = Circle(
        radius=radius,
        color=color,
        stroke_width=2,
        stroke_opacity=0.65,
    )

    electrons = VGroup()

    for index in range(electron_count):

        angle = (
            2 * math.pi * index
            / electron_count
        )

        position = [
            radius * math.cos(angle),
            radius * math.sin(angle),
            0,
        ]

        electron = create_electron(
            radius=min(0.10, radius * 0.15),
            show_charge=False,
        )

        electron.move_to(position)

        electrons.add(electron)

    return {
        "group": VGroup(shell, electrons),
        "shell": shell,
        "electrons": electrons,
    }
