
import json

from pathlib import Path

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)

from animation_engine.visual_objects.relationships import (
    detect_object_relationships,
)


path = Path(
    "outputs/educational_scenes/"
    "photosynthesis_segment_voice_ready.json"
)

package = json.loads(
    path.read_text(encoding="utf-8")
)

stages = package[
    "source_instruction"
]["config"]["stages"]

expected_rules = [

    [
        "light_to_leaf",
        "carbon_dioxide_to_leaf",
        "water_to_roots",
        "water_transport",
    ],

    [
        "light_to_leaf",
    ],

    [
        "oxygen_release",
    ],

]

total_relationships = 0

for index, stage in enumerate(stages):

    selection = select_visual_objects(
        topic=package["topic"],
        stage_label=stage["label"],
        stage_description=stage["description"],
    )

    result = detect_object_relationships(
        selection,
        stage_description=stage["description"],
    )

    actual = [
        item["rule_id"]
        for item in result["relationships"]
    ]

    print("\nStage:", stage["label"])

    for relationship in result["relationships"]:

        print(
            relationship["source"],
            "--",
            relationship["action"],
            "-->",
            relationship["target"],
            "| Part:",
            relationship["target_part"],
        )

    assert actual == expected_rules[index], (
        f"Stage {index + 1}: "
        f"Expected {expected_rules[index]}, "
        f"received {actual}"
    )

    total_relationships += len(actual)

    print("PASS")


# Negative test:
# Plant respiration must not incorrectly
# inherit photosynthesis oxygen-release rules.

selection = select_visual_objects(
    topic="Plant Respiration",
    stage_description=(
        "Plants consume oxygen "
        "and release carbon dioxide."
    ),
)

result = detect_object_relationships(
    selection,
    stage_description=(
        "Plants consume oxygen "
        "and release carbon dioxide."
    ),
)

assert result["relationship_count"] == 0

print("\nPASS: Unsupported context handled safely.")

print(
    "\nTotal relationships:",
    total_relationships,
)

print("ALL RELATIONSHIP TESTS PASSED")
