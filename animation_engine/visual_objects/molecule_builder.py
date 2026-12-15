
"""
Reusable Molecular Structure Builder.

Creates molecular structures using the existing
atom and chemical bond visual factories.
"""

import math
import numpy as np

from manim import VGroup

from .registry import create_visual_object

from .molecule_registry import (
    get_molecule_definition,
    validate_molecule_definition,
)


ATOM_RADII = {
    "H": 0.22,
    "C": 0.34,
    "N": 0.33,
    "O": 0.33,
    "Cl": 0.38,
}


def build_molecule(
    molecule_name,
    scale=1.0,
):

    if (
        isinstance(scale, bool)
        or not isinstance(scale, (int, float))
        or not math.isfinite(scale)
        or scale <= 0
    ):

        raise ValueError(
            "Scale must be positive and finite."
        )

    definition = get_molecule_definition(
        molecule_name
    )

    validation = validate_molecule_definition(
        definition
    )

    atom_lookup = {}

    atom_group = VGroup()
    bond_group = VGroup()

    bond_lookup = {}

    # ======================================
    # 1. Create all atoms
    # ======================================

    for atom in definition["atoms"]:

        atom_id = atom["id"]
        symbol = atom["symbol"]

        radius = ATOM_RADII[symbol]

        result = create_visual_object(
            "atom",
            parameters={
                "symbol": symbol,
                "radius": radius,
            },
        )

        position = np.array([
            atom["position"][0],
            atom["position"][1],
            0.0,
        ])

        result["group"].move_to(
            position
        )

        atom_lookup[atom_id] = {
            "id": atom_id,
            "symbol": symbol,
            "group": result["group"],
            "parts": result["parts"],
            "radius": radius,
        }

        atom_group.add(
            result["group"]
        )

    # ======================================
    # 2. Create all molecular bonds
    # ======================================

    for index, bond in enumerate(
        definition["bonds"],
        start=1,
    ):

        source = atom_lookup[
            bond["source"]
        ]

        target = atom_lookup[
            bond["target"]
        ]

        start = source["group"].get_center()

        end = target["group"].get_center()

        vector = end - start

        distance = float(
            np.linalg.norm(vector)
        )

        minimum_distance = (
            source["radius"]
            + target["radius"]
        )

        if distance <= minimum_distance:

            raise ValueError(
                "Bonded atoms overlap."
            )

        angle = math.atan2(
            vector[1],
            vector[0],
        )

        result = create_visual_object(
            "chemical_bond",
            parameters={
                "length": distance,
                "bond_order": bond["order"],
            },
        )

        visual = result["group"]

        visual.rotate(angle)

        visual.move_to(
            (start + end) / 2
        )

        bond_id = f"bond_{index}"

        bond_lookup[bond_id] = {
            "id": bond_id,
            "source": bond["source"],
            "target": bond["target"],
            "order": bond["order"],
            "group": visual,
        }

        bond_group.add(visual)

    # ======================================
    # 3. Combine bonds and atoms
    # ======================================

    # Bonds are added first so that
    # atoms appear above the bond lines.

    molecule_group = VGroup(
        bond_group,
        atom_group,
    )

    molecule_group.scale(scale)

    molecule_group.center()

    # ======================================
    # 4. Return structured visual data
    # ======================================

    return {
        "status": "molecule_ready",

        "molecule_id": definition[
            "molecule_id"
        ],

        "name": definition["name"],
        "formula": definition["formula"],
        "geometry": definition["geometry"],

        "bond_angle_degrees": definition.get(
            "bond_angle_degrees"
        ),

        "group": molecule_group,

        "atoms": atom_lookup,
        "bonds": bond_lookup,

        "atom_group": atom_group,
        "bond_group": bond_group,

        "atom_count": len(atom_lookup),
        "bond_count": len(bond_lookup),

        "validation": validation,

        "data_source": (
            "structured_molecular_registry"
        ),

        "additional_ai_calls": 0,
    }
