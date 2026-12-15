"""Run a local Phase 1 test without Streamlit, Manim or Blender.

From the repository root:
    python -m stem_engine.phase1_demo
"""

import json
from .concept_processor import process_topic
from .scene_planner import build_scene_plan
from .validation import validate_topic_result, validate_scene_plan

EXAMPLE_TOPICS = [
    "Explain free fall under gravity",
    "Explain how gradient descent minimizes a loss function",
    "Show how a CNN detects edges using a convolution filter",
    "Explain Ohm's law using a simple circuit",
    "Explain a topic that is not supported yet",
]

def main():
    for topic in EXAMPLE_TOPICS:
        print("\n" + "=" * 72)
        print("USER TOPIC:", topic)
        result = process_topic(topic)
        print("MATCH STATUS:", result["status"])
        if result["status"] != "matched":
            print(result["message"])
            continue

        errors = validate_topic_result(result)
        if errors:
            print("TOPIC VALIDATION ERRORS:", errors)
            continue

        plan = build_scene_plan(result, animation_dimension="2d")
        errors = validate_scene_plan(plan)
        if errors:
            print("SCENE VALIDATION ERRORS:", errors)
            continue

        print("MATCHED CONCEPT:", result["concept_name"])
        print("SUBJECT:", result["subject"])
        print("SCENES:", plan["scene_count"])
        print(json.dumps(plan, indent=2))

if __name__ == "__main__":
    main()
