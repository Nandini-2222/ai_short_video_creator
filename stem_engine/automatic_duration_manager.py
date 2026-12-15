"""Automatic duration management for educational videos."""

import json
import math

from copy import deepcopy
from pathlib import Path

from .duration_controller import analyze_duration

# PHASE20B12_DYNAMIC_PROTECTION
from .dynamic_relationship_guard import (
    capture_dynamic_requirements,
    validate_dynamic_preservation,
)

from .duration_voice_optimizer import (
    optimize_adaptive_voice_duration,
    narration_signature,
)

from .duration_candidate_generator import (
    generate_duration_candidates,
)

from .constraint_aware_compression import (
    compress_narration,
)

from .duration_conflict_resolver import (
    resolve_duration_conflicts,
)

from .duration_recovery_integration import (
    apply_validated_recovery,
)


def build_recovery_budget(
    content,
    voice,
    tolerance=0.05,
):

    analysis = analyze_duration(
        voice,
        tolerance=tolerance,
    )

    if narration_signature(content) != narration_signature(voice):
        raise ValueError("Narration signature mismatch.")

    target = analysis["target_duration"]

    dynamic_requirements = (
        capture_dynamic_requirements(content)
    )

    records = []

    protected_duration = 0.0
    flexible_duration = 0.0

    for scene, measured in zip(
        content["scenes"],
        analysis["scenes"],
    ):

        number = scene["scene_number"]

        segments = scene["narration_segments"]

        dynamic_protected = (
            number in dynamic_requirements
        )

        protected = bool(
            dynamic_protected
            or scene.get("action_narration_ready")
            or (scene.get("scientific_route") or {}).get(
                "scientific_animation"
            )
            or len(segments) != 1
            or segments[0]["visual_reference"]["type"]
            != "whole_scene"
        )

        duration = measured["actual_duration"]
        words = measured["word_count"]

        if protected:
            protected_duration += duration
        else:
            flexible_duration += duration

        records.append({
            "scene_number": number,
            "current_words": words,
            "current_duration": duration,
            "effective_wpm": measured["effective_wpm"],
            "scientific_action_protected": protected,
            "dynamic_relationship_protected": dynamic_protected,
            "recommended_words": words,
        })

    available = target - protected_duration

    ratio = (
        min(1.0, available / flexible_duration)
        if flexible_duration > 0
        else 0.0
    )

    requested = []

    for record in records:

        words = record["current_words"]

        if not record["scientific_action_protected"]:

            maximum = max(
                min(8, words),
                math.floor(words * max(0.0, ratio)),
            )

            record["recommended_words"] = maximum

            if maximum < words:
                requested.append(record["scene_number"])

        recommended = record["recommended_words"]

        record["words_to_reduce"] = words - recommended

        record["requires_narration_revision"] = (
            recommended < words
        )

        record["predicted_duration"] = (
            record["current_duration"]
            if record["scientific_action_protected"]
            else recommended * 60 / record["effective_wpm"]
        )

        record["allocated_duration"] = (
            record["predicted_duration"]
        )

        record["reduction_percent"] = (
            100 * (words - recommended) / words
        )

    predicted = sum(
        record["predicted_duration"]
        for record in records
    )

    current_words = sum(
        record["current_words"]
        for record in records
    )

    recommended_words = sum(
        record["recommended_words"]
        for record in records
    )

    lower = target * (1 - tolerance)
    upper = target * (1 + tolerance)

    return {
        "status": "automatic_recovery_budget_ready",
        "target_duration": target,
        "current_duration": analysis["actual_duration"],
        "protected_duration": protected_duration,
        "allocation_feasible": (
            bool(requested)
            and available > 0
            and predicted <= upper
            and analysis["actual_duration"] > upper
        ),
        "protected_scene_numbers": [
            r["scene_number"]
            for r in records
            if r["scientific_action_protected"]
        ],
        "revision_scene_numbers": requested,
        "current_total_words": current_words,
        "recommended_total_words": recommended_words,
        "total_words_to_reduce": (
            current_words - recommended_words
        ),
        "predicted_duration": predicted,
        "predicted_within_tolerance": (
            lower <= predicted <= upper
        ),
        "scenes": records,
    }



# MINIMAL_CHANGE_RECOVERY_V1

def search_minimal_recovery(
    package,
    budget,
    candidates,
    tolerance=0.05,
    max_combinations=4096,
    max_validations=40,
):

    from itertools import product

    scenes = {
        s["scene_number"]: s
        for s in package["scenes"]
    }

    records = {
        r["scene_number"]: r
        for r in budget["scenes"]
    }

    target = budget["target_duration"]
    lower = target * (1 - tolerance)
    upper = target * (1 + tolerance)

    numbers = sorted(
        budget["revision_scene_numbers"]
    )

    alternatives = []

    for number in numbers:

        scene = scenes[number]
        record = records[number]

        original = scene["narration"]

        options = [original]

        if record["scientific_action_protected"]:
            raise ValueError(
                "Protected scene in recovery search."
            )

        candidate = candidates.get(number)

        if candidate and candidate not in options:
            options.append(candidate)

        # Explore less aggressive compression.
        budgets = sorted({
            record["recommended_words"],
            max(
                record["recommended_words"],
                record["current_words"] - 1,
            ),
            max(
                record["recommended_words"],
                record["current_words"] - 2,
            ),
        })

        for maximum in budgets:

            if maximum >= record["current_words"]:
                continue

            result = compress_narration(
                scene,
                maximum,
                [
                    other["narration"]
                    for n, other in scenes.items()
                    if n != number
                ],
                max_states=100,
            )

            text = result["candidate"]

            if text and text not in options:
                options.append(text)

        alternatives.append(options)

    feasible = []
    examined = 0

    original_duration = sum(
        r["current_duration"]
        for r in records.values()
    )

    for combination in product(*alternatives):

        if examined >= max_combinations:
            break

        examined += 1

        changed = {}
        removed_words = 0
        predicted = original_duration

        for number, text in zip(
            numbers,
            combination,
        ):

            original = scenes[number]["narration"]

            if text == original:
                continue

            record = records[number]

            words = len(text.split())

            reduction = (
                record["current_words"] - words
            )

            if reduction <= 0:
                continue

            changed[number] = text

            removed_words += reduction

            predicted -= (
                reduction * 60.0
                / record["effective_wpm"]
            )

        if changed and lower <= predicted <= upper:

            feasible.append((
                len(changed),
                removed_words,
                abs(predicted - target),
                predicted,
                changed,
            ))

    feasible.sort(
        key=lambda item: item[:3]
    )

    report = {
        "combinations_examined": examined,
        "feasible_combinations": len(feasible),
        "validation_attempts": 0,
        "validation_errors": [],
        "completed": False,
        "additional_ai_calls": 0,
    }

    for option in feasible[:max_validations]:

        changed = option[4]

        revised = deepcopy(budget)

        revised["revision_scene_numbers"] = sorted(
            changed
        )

        for record in revised["scenes"]:

            number = record["scene_number"]

            words = (
                len(changed[number].split())
                if number in changed
                else record["current_words"]
            )

            record["recommended_words"] = words

            record["words_to_reduce"] = (
                record["current_words"] - words
            )

            record["requires_narration_revision"] = (
                number in changed
            )

            duration = (
                words * 60.0 / record["effective_wpm"]
                if number in changed
                else record["current_duration"]
            )

            record["predicted_duration"] = duration
            record["allocated_duration"] = duration

            record["reduction_percent"] = (
                100.0 * record["words_to_reduce"]
                / record["current_words"]
            )

        revised["recommended_total_words"] = sum(
            r["recommended_words"]
            for r in revised["scenes"]
        )

        revised["total_words_to_reduce"] = (
            revised["current_total_words"]
            - revised["recommended_total_words"]
        )

        revised["predicted_duration"] = option[3]
        revised["predicted_within_tolerance"] = True

        report["validation_attempts"] += 1

        try:

            recovered, final_budget = (
                apply_validated_recovery(
                    package,
                    revised,
                    changed,
                    tolerance=tolerance,
                )
            )

        except ValueError as error:

            report["validation_errors"].append(
                str(error)
            )

            continue

        report.update({
            "completed": True,
            "changed_scenes": sorted(changed),
            "removed_words": option[1],
            "predicted_duration": option[3],
        })

        return recovered, final_budget, report

    return None, None, report


def manage_automatic_duration(
    package,
    output_dir,
    rate=165,
    voice_id=None,
    fps=30,
    tolerance=0.05,
    allow_ai=True,
    initial_voice_package=None,
):

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Content-only package required.")

    source = deepcopy(package)

    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    report = {
        "status": "started",
        "additional_ai_calls": 0,
        "voice_generations": 0,
        "recovery_attempted": False,
        "recovery_applied": False,
        "factual_accuracy_verified": False,
        "semantic_alignment_verified": False,
        "manual_voice_quality_verified": False,
    }

    def save(name, data):

        path = output / (name + ".json")

        path.write_text(
            json.dumps(
                data,
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            encoding="utf-8",
        )

        print("[DURATION CHECKPOINT]", path)

    def finish(voice, content, status):

        from .bounded_pacing import apply_bounded_pacing
        voice, pacing = apply_bounded_pacing(voice, output, tolerance)
        if pacing:
            report["bounded_pacing"] = pacing
            if status == "duration_too_short_requires_review":
                status = "duration_ready_with_bounded_pacing"

        analysis = analyze_duration(
            voice,
            tolerance=tolerance,
        )

        report["status"] = status
        report["target_duration"] = analysis["target_duration"]
        report["actual_duration"] = analysis["actual_duration"]
        report["within_tolerance"] = analysis["within_tolerance"]
        report["deviation_percent"] = analysis["deviation_percent"]

        preservation = validate_dynamic_preservation(
            source, voice
        )

        content_preservation = validate_dynamic_preservation(
            source, content
        )

        report["dynamic_relationship_validation"] = preservation
        report["dynamic_content_validation"] = content_preservation

        report["rendering_allowed"] = (
            analysis["within_tolerance"]
            and preservation["preserved"]
            and content_preservation["preserved"]
        )

        if not (
            preservation["preserved"]
            and content_preservation["preserved"]
        ):
            report["status"] = (
                "dynamic_relationship_recovery_requires_review"
            )

        voice["automatic_duration_report"] = deepcopy(report)

        save("final_voice", voice)
        save("final_content", content)
        save("duration_report", report)

        return {
            "report": deepcopy(report),
            "package": voice,
            "content": content,
        }

    print("[DURATION] Starting voice optimization")

    voice = optimize_adaptive_voice_duration(
        package=source,
        output_dir=str(output / "a"),
        rate=rate,
        voice_id=voice_id,
        fps=fps,
        tolerance=tolerance,
        max_corrections=3,
        initial_voice_package=initial_voice_package,
    )

    optimization = voice["duration_optimization_report"]

    report["voice_generations"] += (
        optimization["voice_generations"]
    )

    save("initial_optimized_voice", voice)

    if optimization["within_tolerance"]:

        return finish(
            voice,
            source,
            "duration_ready",
        )

    if (
        optimization["optimized_duration"]
        < source["target_duration"] * (1 - tolerance)
    ):

        # PHASE8F4C_SHORT_NARRATION_RECOVERY
        from .short_narration_recovery import expand_short_narration

        report["recovery_attempted"] = True

        short_budget = build_recovery_budget(
            source, voice, tolerance=tolerance
        )

        expanded, expansion_report = expand_short_narration(
            source, short_budget, tolerance=tolerance
        )

        report["short_narration_recovery"] = expansion_report

        save("short_expansion_report", expansion_report)

        if expanded is not None:
            save("expanded_content", expanded)

            expanded_voice = optimize_adaptive_voice_duration(
                package=expanded,
                output_dir=str(output / "short_recovery"),
                rate=rate,
                voice_id=voice_id,
                fps=fps,
                tolerance=tolerance,
                max_corrections=0,
            )

            expanded_optimization = (
                expanded_voice["duration_optimization_report"]
            )

            report["voice_generations"] += (
                expanded_optimization["voice_generations"]
            )

            if expanded_optimization["within_tolerance"]:
                report["recovery_applied"] = True

                return finish(
                    expanded_voice,
                    expanded,
                    "duration_recovered_by_expansion",
                )

        return finish(
            voice,
            source,
            "duration_too_short_requires_review",
        )

    report["recovery_attempted"] = True

    budget = build_recovery_budget(
        source,
        voice,
        tolerance=tolerance,
    )

    save("recovery_budget", budget)

    if not budget["allocation_feasible"]:

        return finish(
            voice,
            source,
            "duration_allocation_infeasible",
        )

    scenes = {
        s["scene_number"]: s
        for s in source["scenes"]
    }

    records = {
        r["scene_number"]: r
        for r in budget["scenes"]
    }

    requested = set(
        budget["revision_scene_numbers"]
    )

    candidates = {}

    def other_narrations(number, selected):

        return [
            selected.get(n, scene["narration"])
            for n, scene in scenes.items()
            if n != number
        ]

    print("[DURATION] Deterministic compression")

    for number in sorted(requested):

        result = compress_narration(
            scenes[number],
            records[number]["recommended_words"],
            other_narrations(
                number,
                candidates,
            ),
            max_states=100,
        )

        if result["candidate"]:
            candidates[number] = result["candidate"]

    save("deterministic_candidates", candidates)

    print("[DURATION] Minimal-change recovery search")

    recovered, revised_budget, minimal_report = (
        search_minimal_recovery(
            source,
            budget,
            candidates,
            tolerance=tolerance,
        )
    )

    save("minimal_recovery_search", minimal_report)

    report["minimal_recovery_search"] = minimal_report

    unresolved = requested - set(candidates)

    if recovered is None and unresolved and allow_ai:

        print("[DURATION] Bounded AI assistance")

        ai_budget = deepcopy(budget)

        ai_budget["revision_scene_numbers"] = sorted(
            unresolved
        )

        generated = generate_duration_candidates(
            source,
            ai_budget,
            allow_ai=True,
            max_attempts=1,
        )

        report["additional_ai_calls"] += (
            generated["report"]["additional_ai_calls"]
        )

        candidates.update({
            int(number): text
            for number, text in generated["candidates"].items()
        })

        save("ai_candidate_result", generated)

    if recovered is None and set(candidates) == requested:

        try:

            recovered, revised_budget = (
                apply_validated_recovery(
                    source,
                    budget,
                    candidates,
                    tolerance=tolerance,
                )
            )

        except ValueError as error:

            report["initial_recovery_error"] = str(error)

    if recovered is None:

        print("[DURATION] Resolving allocation conflicts")

        options = resolve_duration_conflicts(
            budget,
            candidates,
            tolerance=tolerance,
            max_options=20,
            max_combinations=100000,
        )

        save("conflict_options", options)

        cache = {}

        for option in options["options"]:

            trial = dict(candidates)

            for number, maximum in (
                option["word_budgets"].items()
            ):

                key = (
                    number,
                    maximum,
                    tuple(sorted(trial.items())),
                )

                if key not in cache:

                    result = compress_narration(
                        scenes[number],
                        maximum,
                        other_narrations(number, trial),
                        max_states=100,
                    )

                    cache[key] = result["candidate"]

                if cache[key] is None:
                    break

                trial[number] = cache[key]

            if set(trial) != requested:
                continue

            try:

                recovered, revised_budget = (
                    apply_validated_recovery(
                        source,
                        budget,
                        trial,
                        tolerance=tolerance,
                    )
                )

                break

            except ValueError:
                continue

    if recovered is None:

        return finish(
            voice,
            source,
            "duration_recovery_requires_review",
        )

    report["recovery_applied"] = True

    recovered["additional_ai_calls"] = (
        source.get("additional_ai_calls", 0)
        + report["additional_ai_calls"]
    )

    save("recovered_content", recovered)
    save("redistributed_budget", revised_budget)

    print("[DURATION] Verifying recovered narration")

    recovered_voice = optimize_adaptive_voice_duration(
        package=recovered,
        output_dir=str(output / "b"),
        rate=optimization["selected_voice_rate"],
        voice_id=voice_id,
        fps=fps,
        tolerance=tolerance,
        max_corrections=3,
    )

    recovered_optimization = (
        recovered_voice["duration_optimization_report"]
    )

    report["voice_generations"] += (
        recovered_optimization["voice_generations"]
    )

    save("recovered_voice", recovered_voice)

    if recovered_optimization["within_tolerance"]:

        return finish(
            recovered_voice,
            recovered,
            "duration_recovered",
        )

    if abs(
        recovered_optimization["deviation_percent"]
    ) < abs(
        optimization["deviation_percent"]
    ):

        return finish(
            recovered_voice,
            recovered,
            "recovered_duration_requires_review",
        )

    return finish(
        voice,
        source,
        "duration_recovery_not_improved",
    )
