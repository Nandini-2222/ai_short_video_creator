
import json
import re

from copy import deepcopy
from itertools import combinations

from .learning_objective_coverage import normalize_terms
from .adaptive_content_quality import (
    calculate_narration_similarity,
    evaluate_content_quality,
)
from .duration_narration_repair import apply_narration_budget
from .adaptive_scene_generator import generate_local, MODEL

# SCIENTIFIC_NARRATION_SAFEGUARDS_V1

from .scientific_narration_safeguards import (
    validate_scientific_preservation,
    extract_conditions,
    extract_formulas,
    extract_numbers,
    extract_spoken_number_terms,
)



def validate_candidate(
    scene,
    candidate,
    maximum_words,
    other_narrations=None,
):

    if not isinstance(candidate, str):
        raise ValueError("Candidate must be text.")

    candidate = " ".join(candidate.split())

    count = len(candidate.split())

    if not min(8, maximum_words) <= count <= maximum_words:
        raise ValueError("Candidate violates word budget.")

    original = scene["narration"]

    objective_terms = set(
        normalize_terms(
            " ".join(scene["learning_objectives"])
        )
    )

    original_terms = set(normalize_terms(original))
    candidate_terms = set(normalize_terms(candidate))

    required = objective_terms & original_terms

    if not required.issubset(candidate_terms):
        raise ValueError("Candidate loses objective terms.")

    scientific_report = validate_scientific_preservation(
        original,
        candidate,
    )

    if not scientific_report["valid"]:
        raise ValueError(
            "; ".join(scientific_report["errors"])
        )

    if not candidate.endswith((".", "!", "?")):
        raise ValueError("Incomplete narration ending.")

    for other in other_narrations or []:

        if calculate_narration_similarity(
            candidate, other
        ) >= 0.8:

            raise ValueError("Repeated scene narration.")

    return candidate


def deterministic_candidate(
    scene,
    maximum_words,
    other_narrations=None,
):

    original = scene["narration"]

    sentences = [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+", original
        )
        if sentence.strip()
    ]

    # Bound the search to avoid excessive computation.

    if len(sentences) > 12:
        return None

    valid = []

    for size in range(1, len(sentences) + 1):

        for group in combinations(sentences, size):

            candidate = " ".join(group)

            try:

                candidate = validate_candidate(
                    scene,
                    candidate,
                    maximum_words,
                    other_narrations,
                )

                valid.append(candidate)

            except ValueError:
                continue

    if not valid:
        return None

    return max(
        valid,
        key=lambda text: len(text.split()),
    )


def generate_duration_candidates(
    package,
    budget,
    allow_ai=True,
    max_attempts=2,
):

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Adaptive instructions required.")

    if package["target_duration"] != budget["target_duration"]:
        raise ValueError("Target duration mismatch.")

    if not budget["allocation_feasible"]:
        raise ValueError("Duration allocation is infeasible.")

    if type(max_attempts) is not int or not 0 <= max_attempts <= 2:
        raise ValueError("Maximum two AI attempts allowed.")

    source = deepcopy(package)

    records = {
        item["scene_number"]: item
        for item in budget["scenes"]
    }

    requested = budget["revision_scene_numbers"]

    scenes = {
        scene["scene_number"]: scene
        for scene in source["scenes"]
    }

    if set(records) != set(scenes):
        raise ValueError("Budget scene mismatch.")

    if len(requested) != len(set(requested)):
        raise ValueError("Duplicate revision scene numbers.")

    # Validate every requested scene before any AI calls.

    for number in requested:

        if number not in scenes:
            raise ValueError("Unknown revision scene.")

        scene = scenes[number]
        record = records[number]

        if (
            scene.get("action_narration_ready")
            or (scene.get("scientific_route") or {}).get(
                "scientific_animation"
            )
            or record["scientific_action_protected"]
        ):
            raise ValueError("Scientific scene is protected.")

        if len(scene["narration"].split()) != record["current_words"]:
            raise ValueError("Stale narration budget.")

        maximum = record["recommended_words"]

        if type(maximum) is not int or not (
            1 <= maximum < record["current_words"]
        ):
            raise ValueError("Invalid reduction budget.")

    candidates = {}
    logs = []
    total_calls = 0

    schema = {
        "type": "object",
        "properties": {
            "narration": {"type": "string"}
        },
        "required": ["narration"],
        "additionalProperties": False,
    }

    for number in requested:

        scene = scenes[number]
        maximum = records[number]["recommended_words"]

        others = [
            candidates.get(
                other_number,
                other["narration"],
            )
            for other_number, other in scenes.items()
            if other_number != number
        ]

        candidate = deterministic_candidate(
            scene,
            maximum,
            others,
        )

        method = "deterministic_sentence_selection"
        last_error = None
        calls = 0

        if candidate is None and allow_ai:

            method = "qwen_budget_rewrite"

            context = {
                "topic": source["topic"],
                "scene_title": scene["scene_title"],
                "purpose": scene["purpose"],
                "learning_objectives": scene["learning_objectives"],
                "original_narration": scene["narration"],
                "display_content": scene["display_content"],
                "maximum_words": maximum,
                "required_scientific_conditions": sorted(
                    extract_conditions(scene["narration"])
                ),
                "required_formulas": extract_formulas(
                    scene["narration"]
                ),
                "required_written_numbers": sorted(
                    extract_numbers(scene["narration"])
                ),
                "required_spoken_number_terms": sorted(
                    extract_spoken_number_terms(
                        scene["narration"]
                    )
                ),
            }

            prompt = (
                "Shorten this educational narration. "
                "Preserve its original meaning, conditions, "
                "scientific facts, numbers and learning objectives. "
                "Do not introduce new facts. "
                "Keep it aligned with the existing visuals. "
                "Preserve every required numerical value. "
                "Copy mathematical formulas exactly. "
                "Keep formulas labelled Formula:. "
                "Preserve scientific assumptions and negations. "
                "Do not use isolated labels or sentence fragments. "
                "Remove redundant explanations before removing facts. "
                "Combine related facts into concise sentences. "
                "Use natural complete spoken sentences. "
                f"Use {min(8, maximum)} to {maximum} words. "
                "Return only a JSON object with narration.\n"
                + json.dumps(context, ensure_ascii=False)
            )

            for attempt in range(max_attempts):

                calls += 1
                total_calls += 1

                try:

                    raw = generate_local(
                        prompt=prompt,
                        model=MODEL,
                        temperature=0.0,
                        num_predict=250,
                        num_ctx=4096,
                        timeout=180,
                        retries=1,
                        response_format=schema,
                    )

                    parsed = json.loads(raw)

                    candidate = validate_candidate(
                        scene,
                        parsed["narration"],
                        maximum,
                        others,
                    )

                    break

                except Exception as error:

                    candidate = None
                    last_error = str(error)

                    prompt += (
                        "\nPrevious candidate rejected: "
                        + last_error[:300]
                    )

        if candidate is None:

            logs.append({
                "scene_number": number,
                "status": "candidate_unavailable",
                "additional_ai_calls": calls,
                "error": last_error,
            })

            continue

        candidates[number] = candidate

        logs.append({
            "scene_number": number,
            "status": "accepted",
            "method": method,
            "original_words": len(scene["narration"].split()),
            "candidate_words": len(candidate.split()),
            "maximum_words": maximum,
            "additional_ai_calls": calls,
        })

        print(
            f"[DURATION CANDIDATE] Scene {number}"
            f" | Method: {method}"
            f" | Words: {len(candidate.split())}/{maximum}",
            flush=True,
        )

    completed = set(candidates) == set(requested)

    result = None

    if completed:

        try:

            result = apply_narration_budget(
                source,
                budget,
                candidates,
            )

            quality = evaluate_content_quality(result)

            if not quality["quality_passed"]:
                raise ValueError("Final content quality failed.")

            result["content_quality_report"] = quality

        except ValueError as error:

            completed = False
            result = None

            logs.append({
                "status": "final_validation_failed",
                "error": str(error),
            })

    report = {
        "status": (
            "automatic_duration_candidates_ready"
            if completed
            else "automatic_duration_candidates_require_review"
        ),
        "completed": completed,
        "requested_scenes": list(requested),
        "accepted_scenes": sorted(candidates),
        "candidate_log": logs,
        "additional_ai_calls": total_calls,
        "factual_accuracy_verified": False,
        "semantic_alignment_verified": False,
        "manual_review_required": not completed,
    }

    if result is not None:

        result["additional_ai_calls"] = (
            source.get("additional_ai_calls", 0)
            + total_calls
        )

        result["duration_narration_repair_report"][
            "candidate_source"
        ] = "automatic_hybrid_generation"

        result["duration_candidate_generation_report"] = report

    return {
        "report": report,
        "candidates": candidates,
        "package": result,
    }
