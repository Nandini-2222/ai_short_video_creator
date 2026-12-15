
from .generalized_visual_compiler import (
    assignment_coverage,
    normalize
)

from .educational_reliability import (
    scientific_protected
)


def evaluate_visual_assignments(package):

    planning = package.get(
        "visual_aware_planning"
    ) or {}

    assignments = planning.get(
        "assignments", {}
    )

    issues = []
    required_labels = []

    for scene in package.get("scenes", []):

        if scientific_protected(scene):
            continue

        number = scene["scene_number"]

        assignment = assignments.get(
            str(number)
        )

        if assignment:

            coverage = assignment_coverage(
                scene, assignment
            )

            required_labels.extend(
                coverage["required"]
            )

            if coverage["missing"]:

                issues.append({
                    "type":
                        "missing_visual_assignment",
                    "scene_number": number,
                    "missing":
                        coverage["missing"],
                    "severity": "error"
                })

        display = [
            normalize(item)
            for item in scene.get(
                "display_content", []
            )
            if isinstance(item, str)
            and normalize(item)
        ]

        if len(display) != len(set(display)):

            issues.append({
                "type":
                    "duplicate_display_labels",
                "scene_number": number,
                "severity": "error"
            })

    required_labels = list(
        dict.fromkeys(required_labels)
    )

    summaries = [
        scene for scene in package.get(
            "scenes", []
        )
        if scene.get("role") == "summary"
        and not scientific_protected(scene)
    ]

    summary = " ".join(
        scene.get("narration", "")
        for scene in summaries
    )

    coverage = assignment_coverage(
        {"narration": summary},
        {"labels": required_labels}
    )

    if coverage["missing"]:

        issues.append({
            "type":
                "incomplete_visual_summary",
            "scene_numbers": [
                scene["scene_number"]
                for scene in summaries
            ],
            "missing": coverage["missing"],
            "severity": "error"
        })

    return {
        "applicable": bool(assignments),
        "passed": not issues,
        "issues": issues,
        "error_count": len(issues),
        "summary_coverage": coverage,
        "semantic_accuracy_verified": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0
    }
