
from animation_engine.visual_objects.registry import (
    get_available_objects,
    create_visual_object,
)

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)


CHEMISTRY_OBJECT_IDS = {
    "atom",
    "electron",
    "proton",
    "neutron",
    "chemical_bond",
    "electron_shell",
}


print("=" * 60)
print("CHEMISTRY VISUAL OBJECT FACTORY TEST")
print("=" * 60)


objects = get_available_objects(
    category="chemistry"
)


# Carbon dioxide and oxygen were already
# registered under the Chemistry category.

assert CHEMISTRY_OBJECT_IDS.issubset(
    objects.keys()
)


for object_id in sorted(
    CHEMISTRY_OBJECT_IDS
):

    definition = objects[object_id]

    result = create_visual_object(
        object_id
    )

    assert result["group"] is not None

    assert result["group"].width > 0

    assert set(result["parts"]) == set(
        definition["named_parts"]
    )

    print(
        "PASS:",
        object_id,
        "| Parts:",
        list(result["parts"].keys()),
    )


print("\n" + "=" * 60)
print("CUSTOM PARAMETER TESTS")
print("=" * 60)


for symbol in (
    "H", "C", "O", "Na", "Cl"
):

    atom = create_visual_object(
        "atom",
        parameters={
            "symbol": symbol,
        },
    )

    assert atom["group"].width > 0

    print(
        "PASS: Atom",
        symbol,
    )


for order in (1, 2, 3):

    bond = create_visual_object(
        "chemical_bond",
        parameters={
            "bond_order": order,
        },
    )

    assert len(bond["group"]) == order

    print(
        "PASS: Bond order",
        order,
    )


shell = create_visual_object(
    "electron_shell",
    parameters={
        "electron_count": 8,
    },
)

assert len(
    shell["parts"]["electrons"]
) == 8

print(
    "PASS: Shell with 8 electrons"
)


print("\n" + "=" * 60)
print("AUTOMATIC OBJECT SELECTION TESTS")
print("=" * 60)


tests = [

    {
        "topic": "Atomic Structure",
        "description": (
            "Atoms contain protons, neutrons "
            "and electrons."
        ),
        "expected": {
            "atom",
            "proton",
            "neutron",
            "electron",
        },
    },

    {
        "topic": "Covalent Bonding",
        "description": (
            "Atoms form chemical bonds "
            "by sharing electrons."
        ),
        "expected": {
            "atom",
            "chemical_bond",
            "electron",
        },
    },

    {
        "topic": "Ionic Bonding",
        "description": (
            "Electron transfer occurs "
            "between atoms."
        ),
        "expected": {
            "atom",
            "electron",
        },
    },

    {
        "topic": "Electron Configuration",
        "description": (
            "Electrons occupy electron shells "
            "around atoms."
        ),
        "expected": {
            "atom",
            "electron",
            "electron_shell",
        },
    },

    {
        "topic": "Free Fall",
        "description": (
            "A ball falls towards the ground "
            "under gravity."
        ),
        "expected": {
            "ball",
            "ground",
            "force_arrow",
        },
    },

    {
        "topic": "Photosynthesis",
        "description": (
            "Plants use sunlight, water "
            "and carbon dioxide."
        ),
        "expected": {
            "plant",
            "sun",
            "water_droplet",
            "carbon_dioxide",
        },
    },

]


for test in tests:

    selection = select_visual_objects(
        topic=test["topic"],
        stage_description=test["description"],
    )

    actual = {
        item["object_id"]
        for item in selection["selected_objects"]
    }

    assert actual == test["expected"], (
        f"Failed: {test['topic']}. "
        f"Expected {test['expected']}, "
        f"received {actual}"
    )

    print(
        "PASS:",
        test["topic"],
        "| Objects:",
        sorted(actual),
    )


print(
    "\nTotal registered objects:",
    len(get_available_objects()),
)

print(
    "ALL CHEMISTRY VISUAL OBJECT TESTS PASSED"
)
