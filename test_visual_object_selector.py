
import json

from stem_engine.hybrid_generator import (
    generate_hybrid_instruction,
)

from stem_engine.scene_content_generator import (
    generate_scene_content,
)

from animation_engine.visual_objects.registry import (
    get_available_objects,
    create_visual_object,
)

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)


print("=" * 60)
print("AVAILABLE VISUAL OBJECTS")
print("=" * 60)

objects = get_available_objects()

for object_id, definition in objects.items():

    print(
        object_id,
        "|",
        definition["category"],
    )


print("\n" + "=" * 60)
print("OBJECT FACTORY TEST")
print("=" * 60)

for object_id in objects:

    result = create_visual_object(
        object_id
    )

    assert result["group"] is not None

    print(
        "PASS:",
        object_id,
        "| Parts:",
        list(result["parts"].keys()),
    )


print("\n" + "=" * 60)
print("AUTOMATIC STAGE OBJECT SELECTION")
print("=" * 60)

hybrid = generate_hybrid_instruction(
    "Photosynthesis"
)

content = generate_scene_content(
    hybrid
)

stages = content[
    "source_instruction"
]["config"]["stages"]

for index, stage in enumerate(
    stages,
    start=1,
):

    result = select_visual_objects(
        topic=content["topic"],
        stage_label=stage["label"],
        stage_description=stage["description"],
    )

    print(
        f"\nStage {index}:",
        stage["label"],
    )

    print(
        "Description:",
        stage["description"],
    )

    print(
        "Selected objects:",
        [
            item["object_id"]
            for item in result["selected_objects"]
        ],
    )

    print(
        json.dumps(
            result,
            indent=4,
        )
    )


print("\n" + "=" * 60)
print("ADDITIONAL SELECTOR TESTS")
print("=" * 60)

tests = [

    {
        "topic": "Water Cycle",
        "stage_description": (
            "Sunlight heats water."
        ),
        "expected": {
            "sun",
            "water_droplet",
        },
    },

    {
        "topic": "Plant Respiration",
        "stage_description": (
            "Plants use oxygen and release "
            "carbon dioxide."
        ),
        "expected": {
            "plant",
            "oxygen",
            "carbon_dioxide",
        },
    },

    {
        "topic": "Artificial Neural Network",
        "stage_description": (
            "Neurons process numerical inputs."
        ),
        "expected": set(),
    },

]

for test in tests:

    result = select_visual_objects(
        topic=test["topic"],
        stage_description=test[
            "stage_description"
        ],
    )

    actual = {
        item["object_id"]
        for item in result["selected_objects"]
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


print("\nALL SELECTOR TESTS PASSED")
