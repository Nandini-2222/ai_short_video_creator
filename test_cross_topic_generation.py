
"""
Cross-topic educational generation testing.

Tests the existing generalized animation engine
across multiple educational subjects.

Does not render videos.
"""

import json
from pathlib import Path
from datetime import datetime
from time import perf_counter

from stem_engine.educational_content_generator import (
    generate_structured_animation_instruction,
)

from stem_engine.relationship_enforcement import (
    validate_educational_relationships,
)


TEST_TOPICS = [
    ("Feedforward Neural Network", "network"),
    ("Decision Tree Classification", "network"),
    ("Closed Loop Control System", "network"),
    ("Food Web", "network"),
    ("Movement of a Simple Pendulum", "motion"),
    ("Sine Wave", "graph"),
    ("DNA Replication", "process"),
    ("Compiler Working", "process"),
]


OUTPUT_DIR = Path(
    "outputs/cross_topic_tests"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


results = []

run_id = datetime.now().strftime(
    "%Y%m%d_%H%M%S"
)


for index, (topic, expected_component) in enumerate(
    TEST_TOPICS,
    start=1,
):

    print("\n" + "=" * 65)

    print(
        f"TEST {index}/{len(TEST_TOPICS)}"
    )

    print(f"Topic: {topic}")

    print(
        f"Expected component: {expected_component}"
    )

    print("=" * 65)

    start_time = perf_counter()

    report = {
        "topic": topic,
        "expected_component": expected_component,
        "actual_component": None,
        "status": "failed",
        "relationship_validation": None,
        "message": "",
    }

    try:

        result = generate_structured_animation_instruction(
            topic=topic,
            level="beginner",
            dimension="2d",
        )

        if result.get("status") != "success":

            report["message"] = str(
                result.get(
                    "message",
                    result.get("status"),
                )
            )

        else:

            instruction = result["instruction"]

            actual_component = instruction[
                "component_type"
            ]

            report["actual_component"] = (
                actual_component
            )

            relationship_valid = True

            if actual_component == "network":

                relationship_result = (
                    validate_educational_relationships(
                        topic,
                        instruction["config"],
                    )
                )

                relationship_valid = (
                    relationship_result["valid"]
                )

                report["relationship_validation"] = {
                    "valid": relationship_valid,
                    "profile": relationship_result[
                        "profile"
                    ]["selected_profile"],
                    "completed_checks": relationship_result[
                        "completed_checks"
                    ],
                    "errors": relationship_result[
                        "errors"
                    ],
                    "warnings": relationship_result[
                        "warnings"
                    ],
                }

            if (
                actual_component == expected_component
                and relationship_valid
            ):

                report["status"] = "passed"

                report["message"] = (
                    "Expected component and "
                    "applicable validation checks passed."
                )

            else:

                report["message"] = (
                    "Component mismatch or "
                    "relationship validation failure."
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
                "component_type": actual_component,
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

    print(
        "\nRESULT:",
        report["status"].upper(),
    )

    print(
        "Actual component:",
        report["actual_component"],
    )

    print(
        "Message:",
        report["message"],
    )

    print(
        "Duration:",
        report["duration_seconds"],
        "seconds",
    )


# ==================================================
# FINAL TEST SUMMARY
# ==================================================

passed = sum(
    item["status"] == "passed"
    for item in results
)

failed = len(results) - passed


print("\n" + "=" * 65)

print("CROSS-TOPIC GENERATION TEST SUMMARY")

print("=" * 65)


for item in results:

    print(
        f"{item['status'].upper()}: "
        f"{item['topic']} | "
        f"Expected: {item['expected_component']} | "
        f"Actual: {item['actual_component']}"
    )


print(f"\nTotal tests: {len(results)}")

print(f"Passed: {passed}")

print(f"Failed: {failed}")


report_path = (
    OUTPUT_DIR
    / f"cross_topic_report_{run_id}.json"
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
        allow_nan=False,
    )


print(
    "\nReport saved:",
    report_path,
)
