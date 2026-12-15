
from animation_engine.visual_objects.registry import (
    get_available_objects,
    create_visual_object,
)

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)


print("=" * 60)
print("PHYSICS VISUAL OBJECT FACTORY TEST")
print("=" * 60)

objects = get_available_objects(
    category="physics"
)

assert len(objects) == 5

for object_id, definition in objects.items():

    result = create_visual_object(
        object_id
    )

    assert result["group"] is not None

    assert result["group"].width > 0
    assert result["group"].height > 0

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
print("AUTOMATIC PHYSICS OBJECT SELECTION")
print("=" * 60)


tests = [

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
        "topic": "Projectile Motion",
        "description": (
            "A ball follows a curved trajectory "
            "under gravity before landing."
        ),
        "expected": {
            "ball",
            "ground",
            "force_arrow",
        },
    },

    {
        "topic": "Simple Pendulum",
        "description": (
            "A pendulum bob swings "
            "from a fixed support."
        ),
        "expected": {
            "ball",
            "support",
        },
    },

    {
        "topic": "Hooke's Law",
        "description": (
            "A spring stretches when "
            "a force is applied."
        ),
        "expected": {
            "spring",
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


print("\nTotal registered objects:",
      len(get_available_objects()))

print("ALL PHYSICS VISUAL OBJECT TESTS PASSED")
