from .visual_quality_engine import detect_sentence_repetition

import re

from collections import Counter
from difflib import SequenceMatcher
from itertools import combinations


def normalize_narration(text):

    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def calculate_narration_similarity(first, second):

    first = normalize_narration(first)
    second = normalize_narration(second)

    if not first or not second:
        return 0.0

    return SequenceMatcher(
        None,
        first,
        second,
        autojunk=False,
    ).ratio()


def evaluate_content_quality(
    package,
    similarity_threshold=0.80,
):

    scenes = package["scenes"]

    issues = []
    comparisons = []

    # Check every pair of scenes.

    for first, second in combinations(scenes, 2):

        first_text = normalize_narration(
            first["narration"]
        )

        second_text = normalize_narration(
            second["narration"]
        )

        similarity = calculate_narration_similarity(
            first["narration"],
            second["narration"],
        )

        comparisons.append({
            "first_scene": first["scene_number"],
            "second_scene": second["scene_number"],
            "similarity": round(similarity, 4),
        })

        if first_text and first_text == second_text:

            issues.append({
                "type": "exact_duplicate",
                "severity": "error",
                "reference_scene": first["scene_number"],
                "affected_scene": second["scene_number"],
                "similarity": 1.0,
                "message": (
                    "Narration is identical to an earlier scene."
                ),
            })

        elif (
            similarity >= similarity_threshold
            and second["role"] != "summary"
        ):

            issues.append({
                "type": "high_similarity",
                "severity": "warning",
                "reference_scene": first["scene_number"],
                "affected_scene": second["scene_number"],
                "similarity": round(similarity, 4),
                "message": (
                    "Narration may repeat earlier content."
                ),
            })

    # SENTENCE_REPETITION_ANALYSIS_V1

    issues.extend(
        detect_sentence_repetition(scenes)
    )

    # Check titles and narration.

    titles = Counter(
        scene["scene_title"].strip().casefold()
        for scene in scenes
    )

    for scene in scenes:

        number = scene["scene_number"]

        title = scene["scene_title"].strip().casefold()

        if titles[title] > 1:

            issues.append({
                "type": "duplicate_title",
                "severity": "error",
                "affected_scene": number,
                "message": "Scene title is not unique.",
            })

        if not scene["narration"].strip():

            issues.append({
                "type": "empty_narration",
                "severity": "error",
                "affected_scene": number,
                "message": "Narration is empty.",
            })

        if re.fullmatch(
            r"learning objective\s+\d+",
            title,
        ):

            issues.append({
                "type": "generic_title",
                "severity": "warning",
                "affected_scene": number,
                "message": (
                    "Use a meaningful educational title."
                ),
            })

        route = scene.get("scientific_route") or {}

        if route.get("scientific_animation"):

            issues.append({
                "type": "scientific_alignment_review",
                "severity": "review",
                "affected_scene": number,
                "model": route.get("model"),
                "message": (
                    "Verify narration against the "
                    "actual scientific animation example."
                ),
            })

    from .knowledge_grounding import diagnostics, extract_evidence
    for scene in scenes:
        for severity, code, message in diagnostics(scene["narration"], scene.get("display_content", [])):
            issues.append(dict(type=code, severity=severity, affected_scene=scene["scene_number"], message=message))

    errors = [
        issue for issue in issues
        if issue["severity"] == "error"
    ]

    warnings = [
        issue for issue in issues
        if issue["severity"] == "warning"
    ]

    repair_scenes = sorted({
        issue["affected_scene"]
        for issue in errors
    })

    return {
        "status": "content_quality_evaluated",
        "topic": package["topic"],
        "scene_count": len(scenes),
        "quality_passed": not errors,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "repair_scenes": repair_scenes,
        "similarity_threshold": similarity_threshold,
        "comparisons": comparisons,
        "issues": issues,
        "additional_ai_calls": 0,
        "research_evidence": extract_evidence(package.get("research_report")),
        "factual_accuracy_verified": False,
        "scientific_alignment_verified": False,
    }

# PHASE14D_UPGRADE

_original_evaluate_content_quality = evaluate_content_quality


def evaluate_content_quality(
    package,
    similarity_threshold=0.80
):

    from .automatic_composite_planner import (
        check_protection
    )

    from .knowledge_grounding import (
        has_broken_display
    )

    report = _original_evaluate_content_quality(
        package,
        similarity_threshold
    )

    scenes = {
        scene["scene_number"]: scene
        for scene in package["scenes"]
    }

    issues = report["issues"]

    for issue in issues:

        scene = scenes.get(issue.get("affected_scene"))

        if scene is None:
            continue

        if check_protection(scene):
            continue

        if (
            issue["type"] == "sentence_repetition"
            and issue.get("similarity", 0) >= 0.95
            and scene.get("role") != "summary"
        ):
            issue["severity"] = "error"

        if issue["type"] == "generic_title":
            issue["severity"] = "error"

    for number, scene in scenes.items():

        if check_protection(scene):
            continue

        title = scene["scene_title"].strip()

        if re.fullmatch(
            r"(?:first|next|then|finally|lastly|"
            r"scene\s*\d+|learning objective\s*\d+)",
            title,
            re.I
        ):

            issues.append({
                "type": "meaningless_title",
                "severity": "error",
                "affected_scene": number,
                "message": (
                    "Use a topic-specific educational title."
                )
            })

        if has_broken_display(scene):

            issues.append({
                "type": "broken_display",
                "severity": "error",
                "affected_scene": number,
                "message": (
                    "Display contains incomplete "
                    "or truncated text."
                )
            })

    errors = [
        issue for issue in issues
        if issue["severity"] == "error"
    ]

    warnings = [
        issue for issue in issues
        if issue["severity"] == "warning"
    ]

    report["error_count"] = len(errors)
    report["warning_count"] = len(warnings)

    report["repair_scenes"] = sorted({
        issue["affected_scene"]
        for issue in errors
    })

    report["quality_passed"] = not errors

    report["enhanced_quality_validation"] = True

    return report



# PHASE15B_RELIABILITY_UPGRADE

_phase15_previous_quality = evaluate_content_quality


def evaluate_content_quality(
    package,
    similarity_threshold=0.80
):

    from .educational_reliability import (
        package_issues
    )

    report = _phase15_previous_quality(
        package,
        similarity_threshold
    )

    issues = report["issues"]

    for issue in package_issues(package):

        if not any(
            old.get("type") == issue.get("type")
            and old.get("affected_scene")
                == issue.get("affected_scene")
            and old.get("reference_scene")
                == issue.get("reference_scene")
            for old in issues
        ):
            issues.append(issue)

    errors = [
        issue for issue in issues
        if issue["severity"] == "error"
    ]

    warnings = [
        issue for issue in issues
        if issue["severity"] == "warning"
    ]

    report["error_count"] = len(errors)
    report["warning_count"] = len(warnings)

    report["repair_scenes"] = sorted({
        issue["affected_scene"]
        for issue in errors
    })

    report["quality_passed"] = not errors

    report["educational_reliability_validation"] = True

    return report
