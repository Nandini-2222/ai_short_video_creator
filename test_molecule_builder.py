
import math
import numpy as np

from copy import deepcopy

from animation_engine.visual_objects.molecule_registry import (
    get_available_molecules,
    get_molecule_definition,
    validate_molecule_definition,
)

from animation_engine.visual_objects.molecule_builder import (
    build_molecule,
)


print("=" * 60)
print("MOLECULAR STRUCTURE BUILDER TEST")
print("=" * 60)


tests = [

    ("H2", 2, [1]),
    ("O2", 2, [2]),
    ("N2", 2, [3]),
    ("H2O", 3, [1, 1]),
    ("CO2", 3, [2, 2]),
    ("HCl", 2, [1]),

]


for name, expected_atoms, expected_orders in tests:

    result = build_molecule(name)

    assert result["status"] == "molecule_ready"

    assert result["atom_count"] == expected_atoms

    assert result["bond_count"] == len(
        expected_orders
    )

    actual_orders = sorted([
        bond["order"]
        for bond in result["bonds"].values()
    ])

    assert actual_orders == sorted(
        expected_orders
    )

    assert result["validation"]["valid"]

    assert result["group"].width > 0

    assert result["additional_ai_calls"] == 0

    print(
        "PASS:",
        result["name"],
        "| Formula:", result["formula"],
        "| Atoms:", result["atom_count"],
        "| Bonds:", actual_orders,
    )


print("\n" + "=" * 60)
print("MOLECULAR GEOMETRY TESTS")
print("=" * 60)


def calculate_angle(
    molecule,
    first,
    center,
    last,
):

    atoms = molecule["atoms"]

    a = atoms[first]["group"].get_center()

    b = atoms[center]["group"].get_center()

    c = atoms[last]["group"].get_center()

    v1 = a - b
    v2 = c - b

    cosine = np.dot(v1, v2) / (
        np.linalg.norm(v1)
        * np.linalg.norm(v2)
    )

    cosine = np.clip(
        cosine,
        -1,
        1,
    )

    return math.degrees(
        math.acos(cosine)
    )


water = build_molecule("water")

angle = calculate_angle(
    water,
    "h1",
    "o1",
    "h2",
)

assert abs(angle - 104.5) < 0.01

print(
    "PASS: Water bond angle",
    round(angle, 2),
)


co2 = build_molecule("CO2")

angle = calculate_angle(
    co2,
    "o1",
    "c1",
    "o2",
)

assert abs(angle - 180) < 0.01

print(
    "PASS: Carbon dioxide bond angle",
    round(angle, 2),
)


print("\n" + "=" * 60)
print("MOLECULE NAME RESOLUTION TESTS")
print("=" * 60)


for alias in (
    "water",
    "Water Molecule",
    "H2O",
    "H₂O",
):

    definition = get_molecule_definition(
        alias
    )

    assert definition["molecule_id"] == "water"

    print("PASS:", alias)


print("\n" + "=" * 60)
print("INVALID MOLECULE VALIDATION TESTS")
print("=" * 60)


original = get_molecule_definition(
    "water"
)


invalid_valency = deepcopy(original)

invalid_valency["bonds"][0]["order"] = 2


invalid_reference = deepcopy(original)

invalid_reference["bonds"][0]["target"] = (
    "unknown_atom"
)


duplicate_bond = deepcopy(original)

duplicate_bond["bonds"].append(
    deepcopy(duplicate_bond["bonds"][0])
)


duplicate_atom = deepcopy(original)

duplicate_atom["atoms"].append(
    deepcopy(duplicate_atom["atoms"][0])
)


invalid_composition = deepcopy(original)

invalid_composition["composition"]["H"] = 3


invalid_tests = [

    ("Invalid valency", invalid_valency),

    ("Unknown atom", invalid_reference),

    ("Duplicate bond", duplicate_bond),

    ("Duplicate atom", duplicate_atom),

    ("Invalid composition", invalid_composition),

]


for name, definition in invalid_tests:

    try:

        validate_molecule_definition(
            definition
        )

    except ValueError:

        print("PASS:", name, "rejected")

    else:

        raise AssertionError(
            f"{name} was accepted."
        )


try:

    build_molecule("unknown molecule")

except ValueError:

    print(
        "PASS: Unsupported molecule rejected"
    )

else:

    raise AssertionError(
        "Unsupported molecule was accepted."
    )


print(
    "\nTotal supported molecules:",
    len(get_available_molecules()),
)

print(
    "ALL MOLECULAR BUILDER TESTS PASSED"
)
