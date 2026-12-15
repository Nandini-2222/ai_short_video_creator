
"""
Molecular Definition Registry.

Stores reusable, structured molecular definitions
for educational visualizations.
"""

import math

from copy import deepcopy
from collections import Counter


# Water geometry: approximately 104.5 degrees.

WATER_HALF_ANGLE = math.radians(104.5 / 2)

WATER_BOND_LENGTH = 1.15

WATER_X = (
    WATER_BOND_LENGTH
    * math.sin(WATER_HALF_ANGLE)
)

WATER_Y = (
    -WATER_BOND_LENGTH
    * math.cos(WATER_HALF_ANGLE)
)


MOLECULE_REGISTRY = {

    "hydrogen": {

        "name": "Hydrogen",
        "formula": "H2",
        "geometry": "linear",

        "aliases": [
            "hydrogen",
            "hydrogen molecule",
            "h2",
        ],

        "composition": {
            "H": 2,
        },

        "atoms": [
            {
                "id": "h1",
                "symbol": "H",
                "position": [-0.55, 0],
            },
            {
                "id": "h2",
                "symbol": "H",
                "position": [0.55, 0],
            },
        ],

        "bonds": [
            {
                "source": "h1",
                "target": "h2",
                "order": 1,
            },
        ],
    },

    "oxygen": {

        "name": "Oxygen",
        "formula": "O2",
        "geometry": "linear",

        "aliases": [
            "oxygen",
            "oxygen molecule",
            "o2",
        ],

        "composition": {
            "O": 2,
        },

        "atoms": [
            {
                "id": "o1",
                "symbol": "O",
                "position": [-0.65, 0],
            },
            {
                "id": "o2",
                "symbol": "O",
                "position": [0.65, 0],
            },
        ],

        "bonds": [
            {
                "source": "o1",
                "target": "o2",
                "order": 2,
            },
        ],
    },

    "nitrogen": {

        "name": "Nitrogen",
        "formula": "N2",
        "geometry": "linear",

        "aliases": [
            "nitrogen",
            "nitrogen molecule",
            "n2",
        ],

        "composition": {
            "N": 2,
        },

        "atoms": [
            {
                "id": "n1",
                "symbol": "N",
                "position": [-0.65, 0],
            },
            {
                "id": "n2",
                "symbol": "N",
                "position": [0.65, 0],
            },
        ],

        "bonds": [
            {
                "source": "n1",
                "target": "n2",
                "order": 3,
            },
        ],
    },

    "water": {

        "name": "Water",
        "formula": "H2O",
        "geometry": "bent",
        "bond_angle_degrees": 104.5,

        "aliases": [
            "water",
            "water molecule",
            "h2o",
        ],

        "composition": {
            "H": 2,
            "O": 1,
        },

        "atoms": [
            {
                "id": "o1",
                "symbol": "O",
                "position": [0, 0],
            },
            {
                "id": "h1",
                "symbol": "H",
                "position": [
                    -WATER_X,
                    WATER_Y,
                ],
            },
            {
                "id": "h2",
                "symbol": "H",
                "position": [
                    WATER_X,
                    WATER_Y,
                ],
            },
        ],

        "bonds": [
            {
                "source": "o1",
                "target": "h1",
                "order": 1,
            },
            {
                "source": "o1",
                "target": "h2",
                "order": 1,
            },
        ],
    },

    "carbon_dioxide": {

        "name": "Carbon Dioxide",
        "formula": "CO2",
        "geometry": "linear",
        "bond_angle_degrees": 180,

        "aliases": [
            "carbon dioxide",
            "carbon dioxide molecule",
            "co2",
        ],

        "composition": {
            "C": 1,
            "O": 2,
        },

        "atoms": [
            {
                "id": "c1",
                "symbol": "C",
                "position": [0, 0],
            },
            {
                "id": "o1",
                "symbol": "O",
                "position": [-1.1, 0],
            },
            {
                "id": "o2",
                "symbol": "O",
                "position": [1.1, 0],
            },
        ],

        "bonds": [
            {
                "source": "c1",
                "target": "o1",
                "order": 2,
            },
            {
                "source": "c1",
                "target": "o2",
                "order": 2,
            },
        ],
    },

    "hydrogen_chloride": {

        "name": "Hydrogen Chloride",
        "formula": "HCl",
        "geometry": "linear",

        "aliases": [
            "hydrogen chloride",
            "hydrogen chloride molecule",
            "hcl",
        ],

        "composition": {
            "H": 1,
            "Cl": 1,
        },

        "atoms": [
            {
                "id": "h1",
                "symbol": "H",
                "position": [-0.6, 0],
            },
            {
                "id": "cl1",
                "symbol": "Cl",
                "position": [0.6, 0],
            },
        ],

        "bonds": [
            {
                "source": "h1",
                "target": "cl1",
                "order": 1,
            },
        ],
    },

}


# Limited valency rules for the initial
# neutral covalent molecular structures.

SUPPORTED_VALENCY = {
    "H": 1,
    "C": 4,
    "N": 3,
    "O": 2,
    "Cl": 1,
}


def normalize_molecule_name(value):

    if not isinstance(value, str):

        raise TypeError(
            "Molecule name must be a string."
        )

    value = value.casefold()

    value = value.translate(
        str.maketrans(
            "₀₁₂₃₄₅₆₇₈₉",
            "0123456789",
        )
    )

    value = value.replace("_", " ")

    return " ".join(value.split())


def get_available_molecules():

    return deepcopy(MOLECULE_REGISTRY)


def get_molecule_definition(name):

    normalized = normalize_molecule_name(
        name
    )

    for molecule_id, definition in (
        MOLECULE_REGISTRY.items()
    ):

        aliases = [
            molecule_id,
            definition["name"],
            definition["formula"],
            *definition["aliases"],
        ]

        normalized_aliases = {
            normalize_molecule_name(alias)
            for alias in aliases
        }

        if normalized in normalized_aliases:

            result = deepcopy(definition)

            result["molecule_id"] = molecule_id

            return result

    raise ValueError(
        f"Unsupported molecule: {name}"
    )


def validate_molecule_definition(definition):

    atoms = definition["atoms"]
    bonds = definition["bonds"]

    if len(atoms) < 2:

        raise ValueError(
            "At least two atoms are required."
        )

    atom_lookup = {}

    for atom in atoms:

        atom_id = atom["id"]
        symbol = atom["symbol"]
        position = atom["position"]

        if atom_id in atom_lookup:

            raise ValueError(
                f"Duplicate atom ID: {atom_id}"
            )

        if symbol not in SUPPORTED_VALENCY:

            raise ValueError(
                f"Unsupported element: {symbol}"
            )

        if (
            len(position) != 2
            or not all(
                isinstance(v, (int, float))
                and not isinstance(v, bool)
                and math.isfinite(v)
                for v in position
            )
        ):

            raise ValueError(
                f"Invalid position: {atom_id}"
            )

        atom_lookup[atom_id] = atom

    # Check elemental composition.

    composition = dict(
        Counter(
            atom["symbol"]
            for atom in atoms
        )
    )

    if composition != definition["composition"]:

        raise ValueError(
            "Molecular composition mismatch."
        )

    # Validate bonds and calculate valency.

    valencies = {
        atom_id: 0
        for atom_id in atom_lookup
    }

    adjacency = {
        atom_id: set()
        for atom_id in atom_lookup
    }

    seen_bonds = set()

    for bond in bonds:

        source = bond["source"]
        target = bond["target"]
        order = bond["order"]

        if (
            source not in atom_lookup
            or target not in atom_lookup
        ):

            raise ValueError(
                "Bond references an unknown atom."
            )

        if source == target:

            raise ValueError(
                "Self-bonds are not allowed."
            )

        if (
            isinstance(order, bool)
            or not isinstance(order, int)
            or order not in (1, 2, 3)
        ):

            raise ValueError(
                "Invalid bond order."
            )

        pair = frozenset([source, target])

        if pair in seen_bonds:

            raise ValueError(
                "Duplicate bond."
            )

        seen_bonds.add(pair)

        valencies[source] += order
        valencies[target] += order

        adjacency[source].add(target)
        adjacency[target].add(source)

    # Validate supported valency.

    for atom_id, atom in atom_lookup.items():

        expected = SUPPORTED_VALENCY[
            atom["symbol"]
        ]

        actual = valencies[atom_id]

        if actual != expected:

            raise ValueError(
                f"Invalid valency for {atom_id}: "
                f"expected {expected}, got {actual}"
            )

    # Ensure all atoms are connected.

    visited = set()

    stack = [atoms[0]["id"]]

    while stack:

        current = stack.pop()

        if current in visited:

            continue

        visited.add(current)

        stack.extend(
            adjacency[current] - visited
        )

    if len(visited) != len(atoms):

        raise ValueError(
            "Molecule contains disconnected atoms."
        )

    return {
        "valid": True,
        "atom_count": len(atoms),
        "bond_count": len(bonds),
        "composition": composition,
        "valencies": valencies,
    }
