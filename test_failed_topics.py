
"""
Retest previously failed educational topics
after relationship-aware selection improvements.
"""

import json
from pathlib import Path
from time import perf_counter
from datetime import datetime

from stem_engine.educational_content_generator import (
    generate_structured_animation_instruction,
)

from stem_engine.relationship_enforcement import (
    validate_educational_relationships,
)


TEST_TOPICS = [
    (
        "Decision Tree Classification",
        "hierarchical_tree",
    ),
    (
        "Closed Loop Control System",
        "feedback_system",
    ),
]


OUTPUT_DIR = Path(
    "outputs/cross_topic_tests/retest"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

run_id = datetime.now().strftime(
    "%Y%m%d_%H%M%S"
)

results = []


for topic, expected_profile in TEST_TOPICS:

    print("\n" + "=" * 65)
    print("TOPIC:", topic)
    print("EXPECTED COMPONENT: network")
    print("EXPECTED PROFILE:", expected_profile)
    print("=" * 65)

    start_time = perf_counter()

    report = {
        "topic": topic,
        "expected_component": "network",
        "expected_profile": expected_profile,
        "status": "failed",
    }

    try:

        result = generate_structured_animation_instruction(
            topic=topic,
            level="beginner",
            dimension="2d",
        )

        if result.get("status") != "success":

            report["message"] = result.get(
                "message",
                result.get("status"),
            )

            report["generation_details"] = result

        else:

            instruction = result["instruction"]

            component = instruction[
                "component_type"
            ]

            report["actual_component"] = component

            metadata = instruction.get(
                "metadata",
                {},
            )

            report["subject"] = metadata.get(
                "subject"
            )

            report["selection_method"] = metadata.get(
                "selection_method"
            )

            report["learning_takeaways"] = metadata.get(
                "learning_takeaways",
                [],
            )

            if component != "network":

                report["message"] = (
                    "Unexpected animation component."
                )

            else:

                validation = (
                    validate_educational_relationships(
                        topic,
                        instruction["config"],
                    )
                )

                actual_profile = validation[
                    "profile"
                ]["selected_profile"]

                report["actual_profile"] = actual_profile

                report["relationship_valid"] = (
                    validation["valid"]
                )

                report["completed_checks"] = (
                    validation["completed_checks"]
                )

                report["errors"] = validation[
                    "errors"
                ]

                report["warnings"] = validation[
                    "warnings"
                ]

                report["nodes"] = instruction[
                    "config"
                ]["nodes"]

                report["connections"] = instruction[
                    "config"
                ]["connections"]

                if (
                    validation["valid"]
                    and actual_profile == expected_profile
                ):

                    report["status"] = "passed"

                    report["message"] = (
                        "Component and relationship "
                        "validation passed."
                    )

                else:

                    report["message"] = (
                        "Relationship validation failed."
                    )

            safe_name = "_".join(
                topic.lower().split()
            )

            instruction_path = (
                OUTPUT_DIR
                / f"{run_id}_{safe_name}.json"
            )

            package = {
                "topic": topic,
                "level": "beginner",
                "dimension": "2d",
                "component_type": component,
                "instruction": instruction,
                "factual_accuracy_verified": False,
            }

            with instruction_path.open(
                "w",
                encoding="utf-8",
            ) as file:

                json.dump(
                    package,
                    file,
                    indent=4,
                    ensure_ascii=False,
                    allow_nan=False,
                )

            report["instruction_path"] = str(
                instruction_path
            )

    except Exception as error:

        report["status"] = "failed"
        report["message"] = str(error)

    report["duration_seconds"] = round(
        perf_counter() - start_time,
        2,
    )

    results.append(report)

    print("\nTEST RESULT:")

    print(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
            default=str,
        )
    )


# ==================================================
# FINAL SUMMARY
# ==================================================

passed = sum(
    item["status"] == "passed"
    for item in results
)

failed = len(results) - passed

print("\n" + "=" * 65)
print("FAILED TOPICS RETEST SUMMARY")
print("=" * 65)

for item in results:

    print(
        f"{item['status'].upper()}: "
        f"{item['topic']}"
    )

print(f"\nTotal tests: {len(results)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

report_path = (
    OUTPUT_DIR
    / f"retest_report_{run_id}.json"
)

with report_path.open(
    "w",
    encoding="utf-8",
) as file:

    json.dump(
        {
            "total_tests": len(results),
            "passed": passed,
            "failed": failed,
            "results": results,
            "factual_accuracy_verified": False,
        },
        file,
        indent=4,
        ensure_ascii=False,
        default=str,
    )

print("\nReport saved:", report_path)
