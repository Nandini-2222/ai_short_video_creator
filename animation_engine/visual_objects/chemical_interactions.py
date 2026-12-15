
"""
Structured Chemical Interaction Definitions.

Supports simplified ionic and covalent
bonding demonstrations.
"""

from copy import deepcopy


VALENCE_ELECTRONS = {
    "H": 1,
    "N": 5,
    "O": 6,
    "Na": 1,
    "Mg": 2,
    "Cl": 7,
}


TARGET_ELECTRONS = {
    "H": 2,
    "N": 8,
    "O": 8,
    "Cl": 8,
}


CHEMICAL_INTERACTIONS = {

    "sodium_chloride": {
        "name": "Sodium Chloride",
        "formula": "NaCl",
        "interaction_type": "ionic",
        "elements": ["Na", "Cl"],
        "initial_electrons": [1, 7],
        "transfer_count": 1,
        "final_charges": [1, -1],
        "aliases": [
            "nacl",
            "sodium chloride",
            "ionic bonding",
        ],
    },

    "magnesium_oxide": {
        "name": "Magnesium Oxide",
        "formula": "MgO",
        "interaction_type": "ionic",
        "elements": ["Mg", "O"],
        "initial_electrons": [2, 6],
        "transfer_count": 2,
        "final_charges": [2, -2],
        "aliases": [
            "mgo",
            "magnesium oxide",
        ],
    },

    "hydrogen": {
        "name": "Hydrogen",
        "formula": "H2",
        "interaction_type": "covalent",
        "elements": ["H", "H"],
        "initial_electrons": [1, 1],
        "shared_pairs": 1,
        "aliases": [
            "h2",
            "hydrogen",
            "covalent bonding",
        ],
    },

    "oxygen": {
        "name": "Oxygen",
        "formula": "O2",
        "interaction_type": "covalent",
        "elements": ["O", "O"],
        "initial_electrons": [6, 6],
        "shared_pairs": 2,
        "aliases": [
            "o2",
            "oxygen",
        ],
    },

    "nitrogen": {
        "name": "Nitrogen",
        "formula": "N2",
        "interaction_type": "covalent",
        "elements": ["N", "N"],
        "initial_electrons": [5, 5],
        "shared_pairs": 3,
        "aliases": [
            "n2",
            "nitrogen",
        ],
    },

}


def normalize_name(value):

    if not isinstance(value, str):
        raise TypeError(
            "Interaction name must be a string."
        )

    value = value.casefold()

    value = value.translate(
        str.maketrans(
            "₀₁₂₃₄₅₆₇₈₉",
            "0123456789",
        )
    )

    return " ".join(
        value.replace("_", " ").split()
    )


def get_available_interactions():

    return deepcopy(
        CHEMICAL_INTERACTIONS
    )


def get_interaction_definition(name):

    normalized = normalize_name(name)

    for interaction_id, definition in (
        CHEMICAL_INTERACTIONS.items()
    ):

        aliases = [
            interaction_id,
            definition["name"],
            definition["formula"],
            *definition["aliases"],
        ]

        if normalized in {
            normalize_name(alias)
            for alias in aliases
        }:

            result = deepcopy(definition)

            result["interaction_id"] = (
                interaction_id
            )

            return result

    raise ValueError(
        f"Unsupported interaction: {name}"
    )


def validate_interaction(definition):

    elements = definition["elements"]

    electrons = definition[
        "initial_electrons"
    ]

    interaction_type = definition[
        "interaction_type"
    ]

    if (
        len(elements) != 2
        or len(electrons) != 2
    ):
        raise ValueError(
            "Exactly two atoms are required."
        )

    for element, count in zip(
        elements, electrons
    ):

        if element not in VALENCE_ELECTRONS:
            raise ValueError(
                f"Unsupported element: {element}"
            )

        if (
            type(count) is not int
            or count != VALENCE_ELECTRONS[element]
        ):
            raise ValueError(
                "Invalid valence electron count."
            )

    initial_total = sum(electrons)

    if interaction_type == "ionic":

        count = definition["transfer_count"]

        if (
            type(count) is not int
            or count <= 0
            or count != electrons[0]
        ):
            raise ValueError(
                "Invalid electron transfer count."
            )

        if elements[0] not in ("Na", "Mg"):
            raise ValueError(
                "Unsupported electron donor."
            )

        if elements[1] not in ("O", "Cl"):
            raise ValueError(
                "Unsupported electron acceptor."
            )

        final_electrons = [
            electrons[0] - count,
            electrons[1] + count,
        ]

        if final_electrons[1] != 8:
            raise ValueError(
                "Acceptor octet is incomplete."
            )

        expected_charges = [
            count,
            -count,
        ]

        if (
            definition["final_charges"]
            != expected_charges
        ):
            raise ValueError(
                "Incorrect final ion charges."
            )

        final_total = sum(
            final_electrons
        )

        report = {
            "transferred_electrons": count,
            "final_tracked_electrons":
                final_electrons,
            "final_charges":
                expected_charges,
            "charge_balanced": True,
        }

    elif interaction_type == "covalent":

        pairs = definition["shared_pairs"]

        if (
            type(pairs) is not int
            or pairs not in (1, 2, 3)
            or pairs > min(electrons)
        ):
            raise ValueError(
                "Invalid shared electron pairs."
            )

        if elements[0] != elements[1]:
            raise ValueError(
                "Only supported homonuclear "
                "covalent molecules are allowed."
            )

        for element, count in zip(
            elements, electrons
        ):

            target = TARGET_ELECTRONS.get(
                element
            )

            if (
                target is None
                or count + pairs != target
            ):
                raise ValueError(
                    "Invalid simplified "
                    "electron configuration."
                )

        nonbonding = [
            electrons[0] - pairs,
            electrons[1] - pairs,
        ]

        shared_electrons = pairs * 2

        final_total = (
            sum(nonbonding)
            + shared_electrons
        )

        report = {
            "shared_pairs": pairs,
            "shared_electrons":
                shared_electrons,
            "nonbonding_electrons":
                nonbonding,
            "bond_order": pairs,
        }

    else:

        raise ValueError(
            "Unsupported interaction type."
        )

    if initial_total != final_total:
        raise ValueError(
            "Electron conservation failed."
        )

    return {
        "valid": True,
        "interaction_type":
            interaction_type,
        "initial_electron_total":
            initial_total,
        "final_electron_total":
            final_total,
        "electron_conserved": True,
        **report,
    }


def prepare_chemical_interaction(name):

    definition = get_interaction_definition(
        name
    )

    validation = validate_interaction(
        definition
    )

    return {
        "status": "interaction_ready",
        "definition": definition,
        "validation": validation,
        "data_source":
            "structured_chemical_rules",
        "additional_ai_calls": 0,
    }
