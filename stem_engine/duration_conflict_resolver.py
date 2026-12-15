"""Deterministic duration conflict resolution."""

import math
from itertools import product


def resolve_duration_conflicts(
    budget,
    accepted_candidates,
    tolerance=0.05,
    max_options=20,
    max_combinations=100000,
):
    """Find feasible word budgets without changing accepted narration."""

    if not 0 <= tolerance < 1:
        raise ValueError("Invalid duration tolerance.")

    if max_options < 1 or max_combinations < 1:
        raise ValueError("Invalid search limits.")

    if not budget["allocation_feasible"]:
        raise ValueError("Original allocation is infeasible.")

    target = float(budget["target_duration"])

    if not math.isfinite(target) or target <= 0:
        raise ValueError("Invalid target duration.")

    lower = target * (1 - tolerance)
    upper = target * (1 + tolerance)

    records = {
        int(record["scene_number"]): record
        for record in budget["scenes"]
    }

    if len(records) != len(budget["scenes"]):
        raise ValueError("Duplicate budget scenes.")

    requested = set(budget["revision_scene_numbers"])

    accepted = {
        int(number): text
        for number, text in accepted_candidates.items()
    }

    if not requested.issubset(records):
        raise ValueError("Unknown requested scene.")

    if not set(accepted).issubset(requested):
        raise ValueError("Unexpected accepted scene.")

    unresolved = sorted(requested - set(accepted))

    fixed_duration = 0.0
    rates = {}
    ranges = []

    for number, record in records.items():

        protected = record["scientific_action_protected"]

        if protected and number in requested:
            raise ValueError("Protected scene cannot be revised.")

        if protected or number not in requested:
            duration = float(record["current_duration"])

            if not math.isfinite(duration) or duration < 0:
                raise ValueError("Invalid fixed duration.")

            fixed_duration += duration
            continue

        rate = float(record["effective_wpm"])

        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("Invalid speaking rate.")

        rates[number] = 60.0 / rate

        if number in accepted:
            text = accepted[number]

            if not isinstance(text, str) or not text.strip():
                raise ValueError("Invalid accepted narration.")

            words = len(text.split())

            if words > record["recommended_words"]:
                raise ValueError("Accepted candidate exceeds budget.")

            fixed_duration += words * rates[number]

    for number in unresolved:

        record = records[number]

        minimum = record["recommended_words"]
        maximum = record["current_words"]

        if (
            type(minimum) is not int
            or type(maximum) is not int
            or not 1 <= minimum <= maximum
        ):
            raise ValueError("Invalid word budget range.")

        ranges.append(range(minimum, maximum + 1))

    combinations_count = math.prod(
        len(values) for values in ranges
    )

    if combinations_count > max_combinations:
        return {
            "status": "duration_search_limit_reached",
            "completed": False,
            "unresolved_scenes": unresolved,
            "search_combinations": combinations_count,
            "options": [],
            "additional_ai_calls": 0,
            "actual_duration_verified": False,
        }

    options = []

    for combination in product(*ranges):

        allocation = dict(zip(unresolved, combination))

        predicted = fixed_duration + sum(
            words * rates[number]
            for number, words in allocation.items()
        )

        if not lower <= predicted <= upper:
            continue

        options.append({
            "word_budgets": allocation,
            "predicted_duration": predicted,
            "target_difference": abs(predicted - target),
            "within_exact_target": predicted <= target,
            "total_unresolved_words": sum(combination),
        })

    options.sort(
        key=lambda item: (
            item["target_difference"],
            -item["total_unresolved_words"],
        )
    )

    return {
        "status": (
            "duration_conflict_options_ready"
            if options
            else "duration_conflict_requires_review"
        ),
        "completed": bool(options),
        "target_duration": target,
        "minimum_duration": lower,
        "maximum_duration": upper,
        "fixed_predicted_duration": fixed_duration,
        "unresolved_scenes": unresolved,
        "preserved_candidate_scenes": sorted(accepted),
        "search_combinations": combinations_count,
        "feasible_options": len(options),
        "options": options[:max_options],
        "additional_ai_calls": 0,
        "actual_duration_verified": False,
        "scientific_accuracy_verified": False,
        "semantic_alignment_verified": False,
    }
