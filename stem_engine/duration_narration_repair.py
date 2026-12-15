from copy import deepcopy

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
    build_adaptive_voice_input,
)

from .educational_narration_engine import (
    build_narration_segment,
    validate_narration_segments,
)

from .scene_instruction_builder import (
    validate_render_instruction,
)

from .learning_objective_coverage import (
    evaluate_objective_coverage,
    normalize_terms,
)

from .adaptive_content_quality import (
    evaluate_content_quality,
)


def apply_narration_budget(
    package,
    budget,
    candidates,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Adaptive instructions required.")

    if package["target_duration"] != budget["target_duration"]:
        raise ValueError("Target duration mismatch.")

    if not budget["allocation_feasible"]:
        raise ValueError("Duration allocation is infeasible.")

    result = deepcopy(package)

    records = {
        item["scene_number"]: item
        for item in budget["scenes"]
    }

    expected = set(
        budget["revision_scene_numbers"]
    )

    if set(candidates) != expected:
        raise ValueError("Candidate scene numbers mismatch.")

    if set(records) != {
        scene["scene_number"]
        for scene in result["scenes"]
    }:
        raise ValueError("Budget scene numbers mismatch.")

    repair_log = []

    for scene in result["scenes"]:

        number = scene["scene_number"]
        record = records[number]

        original = scene["narration"]

        original_words = len(original.split())

        if original_words != record["current_words"]:
            raise ValueError(
                f"Scene {number}: stale narration budget."
            )

        route = scene.get("scientific_route") or {}

        protected = (
            scene.get("action_narration_ready")
            or route.get("scientific_animation")
            or record["scientific_action_protected"]
        )

        if protected and number in candidates:
            raise ValueError(
                f"Scene {number}: protected scientific scene."
            )

        if number not in candidates:
            continue

        segments = scene["narration_segments"]

        if (
            len(segments) != 1
            or segments[0]["visual_reference"]["type"]
            != "whole_scene"
        ):
            raise ValueError(
                f"Scene {number}: unsupported segment structure."
            )

        candidate = candidates[number]

        if not isinstance(candidate, str):
            raise ValueError("Narration must be text.")

        candidate = " ".join(candidate.split())

        words = len(candidate.split())

        maximum = record["recommended_words"]

        if not min(8, maximum) <= words <= maximum:
            raise ValueError(
                f"Scene {number}: {words} words exceed "
                f"the permitted budget of {maximum}."
            )

        objectives = set(
            normalize_terms(
                " ".join(scene["learning_objectives"])
            )
        )

        old_terms = set(normalize_terms(original))
        new_terms = set(normalize_terms(candidate))

        lost_terms = (
            objectives & old_terms
        ) - new_terms

        if lost_terms:
            raise ValueError(
                f"Scene {number}: lost objective terms "
                f"{sorted(lost_terms)}."
            )

        instruction = scene["animation_instruction"]

        validation = validate_render_instruction(
            instruction
        )

        if not validation["valid"]:
            raise ValueError(
                str(validation["errors"])
            )

        scene["pre_duration_narration"] = original

        scene["narration"] = candidate

        scene["narration_word_count"] = words

        scene["duration_narration_revised"] = True

        scene["duration_word_budget"] = maximum

        scene["narration_segments"] = [
            build_narration_segment(
                segment_number=1,
                label=segments[0]["label"],
                narration=candidate,
                visual_reference=deepcopy(
                    segments[0]["visual_reference"]
                ),
            )
        ]

        validate_narration_segments(scene)

        scene["learning_objective_coverage"] = (
            evaluate_objective_coverage(
                scene,
                candidate,
            )
        )

        scene["learning_objective_alignment_verified"] = False

        repair_log.append({
            "scene_number": number,
            "original_words": original_words,
            "revised_words": words,
            "word_budget": maximum,
            "words_removed": original_words - words,
            "animation_instruction_preserved": True,
            "objective_terms_preserved": True,
        })

    result["total_narration_words"] = sum(
        len(scene["narration"].split())
        for scene in result["scenes"]
    )

    quality = evaluate_content_quality(result)

    if not quality["quality_passed"]:
        raise ValueError(
            f"Content quality validation failed: {quality}"
        )

    result["duration_narration_repair_report"] = {
        "status": "duration_narration_repair_ready",
        "revised_scene_numbers": sorted(expected),
        "protected_scene_numbers": (
            budget["protected_scene_numbers"]
        ),
        "repair_log": repair_log,
        "total_words_removed": sum(
            item["words_removed"]
            for item in repair_log
        ),
        "animation_instructions_preserved": True,
        "scientific_action_narration_preserved": True,
        "candidate_source": "externally_supplied",
        "factual_accuracy_verified": False,
        "semantic_alignment_verified": False,
        "actual_duration_verified": False,
        "additional_ai_calls": 0,
    }

    validate_adaptive_scene_package(result)

    build_adaptive_voice_input(result)

    return result
