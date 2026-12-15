
from copy import deepcopy

from animation_engine.visual_objects.chemical_interactions import (
    get_available_interactions,
    get_interaction_definition,
    prepare_chemical_interaction,
    validate_interaction,
)


print("=" * 60)
print("CHEMICAL INTERACTION TESTS")
print("=" * 60)


tests = [

    ("NaCl", "ionic", 1, 8),
    ("MgO", "ionic", 2, 8),
    ("H2", "covalent", 1, 2),
    ("O2", "covalent", 2, 12),
    ("N2", "covalent", 3, 10),

]


for name, kind, count, total in tests:

    result = prepare_chemical_interaction(
        name
    )

    validation = result["validation"]

    assert result["status"] == (
        "interaction_ready"
    )

    assert validation["valid"]

    assert validation[
        "interaction_type"
    ] == kind

    assert validation[
        "electron_conserved"
    ]

    assert validation[
        "initial_electron_total"
    ] == total

    assert validation[
        "final_electron_total"
    ] == total

    if kind == "ionic":

        assert validation[
            "transferred_electrons"
        ] == count

        assert validation[
            "final_charges"
        ] == [count, -count]

        assert validation[
            "charge_balanced"
        ]

    else:

        assert validation[
            "shared_pairs"
        ] == count

        assert validation[
            "bond_order"
        ] == count

    print(
        "PASS:",
        name,
        "| Type:", kind,
        "| Transfer/pairs:", count,
        "| Electrons conserved:", total,
    )


print("\n" + "=" * 60)
print("INVALID INTERACTION TESTS")
print("=" * 60)


invalid_transfer = (
    get_interaction_definition("NaCl")
)

invalid_transfer["transfer_count"] = 2


invalid_charge = (
    get_interaction_definition("MgO")
)

invalid_charge["final_charges"] = [
    1, -2
]


invalid_sharing = (
    get_interaction_definition("H2")
)

invalid_sharing["shared_pairs"] = 2


invalid_electrons = (
    get_interaction_definition("O2")
)

invalid_electrons["initial_electrons"] = [
    5, 6
]


invalid_tests = [

    ("Invalid transfer", invalid_transfer),

    ("Invalid charges", invalid_charge),

    ("Invalid shared pairs", invalid_sharing),

    ("Invalid electron count", invalid_electrons),

]


for name, definition in invalid_tests:

    try:

        validate_interaction(definition)

    except ValueError:

        print(
            "PASS:",
            name,
            "rejected",
        )

    else:

        raise AssertionError(
            f"{name} was accepted."
        )


try:

    prepare_chemical_interaction(
        "unknown compound"
    )

except ValueError:

    print(
        "PASS: Unsupported interaction rejected"
    )

else:

    raise AssertionError(
        "Unsupported interaction accepted."
    )


print(
    "\nSupported interactions:",
    len(get_available_interactions()),
)

print(
    "ALL CHEMICAL INTERACTION TESTS PASSED"
)
