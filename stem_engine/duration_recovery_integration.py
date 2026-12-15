"""Integrate validated duration recovery candidates."""

import math
from copy import deepcopy

# PHASE20B12_DYNAMIC_PROTECTION
from .dynamic_relationship_guard import (
    validate_dynamic_preservation,
)

from .duration_candidate_generator import (
    validate_candidate,
)

from .duration_narration_repair import (
    apply_narration_budget,
)


def apply_validated_recovery(
    package,
    budget,
    candidates,
    tolerance=0.05,
):

    if not 0 <= tolerance < 1:
        raise ValueError("Invalid duration tolerance.")

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Content-only package required.")

    if not budget["allocation_feasible"]:
        raise ValueError("Original allocation is infeasible.")

    target = float(budget["target_duration"])

    if not math.isfinite(target) or target <= 0:
        raise ValueError("Invalid target duration.")

    if package["target_duration"] != target:
        raise ValueError("Target duration mismatch.")

    source = deepcopy(package)
    revised_budget = deepcopy(budget)

    scenes = {
        s["scene_number"]: s
        for s in source["scenes"]
    }

    records = {
        r["scene_number"]: r
        for r in revised_budget["scenes"]
    }

    if len(scenes) != len(source["scenes"]):
        raise ValueError("Duplicate source scenes.")

    if len(records) != len(revised_budget["scenes"]):
        raise ValueError("Duplicate budget scenes.")

    if set(scenes) != set(records):
        raise ValueError("Budget scene numbers mismatch.")

    expected = set(
        revised_budget["revision_scene_numbers"]
    )

    normalized = {}

    for key, text in candidates.items():

        number = int(key)

        if number in normalized:
            raise ValueError("Duplicate candidate scene.")

        if not isinstance(text, str):
            raise ValueError("Narration must be text.")

        normalized[number] = " ".join(text.split())

    if set(normalized) != expected:
        raise ValueError("Candidate scene numbers mismatch.")

    predicted = 0.0
    changed = []
    unchanged = []
    allocation_log = []

    for number, scene in scenes.items():

        record = records[number]
        original = scene["narration"]
        original_words = len(original.split())

        if original_words != record["current_words"]:
            raise ValueError(
                f"Scene {number}: stale narration budget."
            )

        protected = (
            scene.get("action_narration_ready")
            or (scene.get("scientific_route") or {}).get(
                "scientific_animation"
            )
            or record["scientific_action_protected"]
        )

        if protected and number in normalized:
            raise ValueError(
                f"Scene {number}: protected scientific scene."
            )

        if number not in normalized:

            duration = float(record["current_duration"])

            if not math.isfinite(duration) or duration < 0:
                raise ValueError("Invalid scene duration.")

            predicted += duration
            continue

        candidate = normalized[number]
        words = len(candidate.split())

        others = [
            normalized.get(n, s["narration"])
            for n, s in scenes.items()
            if n != number
        ]

        validate_candidate(
            scene,
            candidate,
            original_words,
            others,
        )

        rate = float(record["effective_wpm"])

        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("Invalid speaking rate.")

        duration = words * 60.0 / rate
        predicted += duration

        previous_budget = record["recommended_words"]

        record["recommended_words"] = words
        record["words_to_reduce"] = original_words - words
        record["predicted_duration"] = duration
        record["allocated_duration"] = duration

        record["reduction_percent"] = (
            100.0 * (original_words - words)
            / original_words
        )

        is_changed = candidate != original

        record["requires_narration_revision"] = is_changed

        if is_changed:
            changed.append(number)
        else:
            unchanged.append(number)

        allocation_log.append({
            "scene_number": number,
            "original_word_budget": previous_budget,
            "recovered_word_budget": words,
            "predicted_duration": duration,
            "narration_changed": is_changed,
        })

    lower = target * (1 - tolerance)
    upper = target * (1 + tolerance)

    if not lower <= predicted <= upper:
        raise ValueError(
            f"Recovered duration {predicted:.3f}s "
            "is outside the permitted tolerance."
        )

    revised_budget["revision_scene_numbers"] = sorted(changed)

    revised_budget["predicted_duration"] = predicted
    revised_budget["predicted_within_tolerance"] = True

    revised_budget["recommended_total_words"] = sum(
        record["recommended_words"]
        if number in normalized
        else record["current_words"]
        for number, record in records.items()
    )

    revised_budget["total_words_to_reduce"] = (
        revised_budget["current_total_words"]
        - revised_budget["recommended_total_words"]
    )

    changed_candidates = {
        number: normalized[number]
        for number in changed
    }

    result = apply_narration_budget(
        source,
        revised_budget,
        changed_candidates,
    )

    result["duration_narration_repair_report"][
        "candidate_source"
    ] = "validated_duration_recovery"

    result["duration_recovery_report"] = {
        "status": "validated_duration_recovery_applied",
        "target_duration": target,
        "predicted_duration": predicted,
        "tolerance_percent": tolerance * 100,
        "predicted_within_tolerance": True,
        "revised_scene_numbers": sorted(changed),
        "retained_original_scene_numbers": sorted(unchanged),
        "protected_scene_numbers": (
            revised_budget["protected_scene_numbers"]
        ),
        "allocation_log": allocation_log,
        "additional_ai_calls": 0,
        "actual_duration_verified": False,
        "factual_accuracy_verified": False,
        "semantic_alignment_verified": False,
        "manual_review_required": True,
    }

    preservation = validate_dynamic_preservation(
        source, result
    )

    if not preservation["preserved"]:
        raise ValueError(
            "Dynamic relationships changed in scenes: "
            + str(preservation["changed_scene_numbers"])
        )

    result["duration_recovery_report"][
        "dynamic_relationship_validation"
    ] = preservation

    return result, revised_budget
