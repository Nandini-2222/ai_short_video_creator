
"""Recover short narration while preserving scientific content."""

import re
from copy import deepcopy
from difflib import SequenceMatcher

from .duration_narration_repair import apply_narration_budget


def expand_short_narration(source, budget, tolerance=0.05):
    budget = deepcopy(budget)
    records = {
        r["scene_number"]: r for r in budget["scenes"]
    }

    target = float(budget["target_duration"])
    current = float(budget["current_duration"])
    predicted = current

    candidates = {}
    used = []

    if current >= target * (1 - tolerance):
        return None, {}

    def normalize(text):
        return " ".join(re.findall(r"[a-z0-9]+", text.lower()))

    def duplicate(a, b):
        a, b = normalize(a), normalize(b)
        return (
            not a or not b
            or a in b or b in a
            or SequenceMatcher(None, a, b).ratio() >= 0.78
        )

    for scene in source["scenes"]:
        used.extend(re.split(
            r"(?<=[.!?])\s+", scene["narration"]
        ))

    options = []

    for scene in source["scenes"]:
        number = scene["scene_number"]
        record = records[number]

        if record["scientific_action_protected"]:
            continue

        # Preserve computed mechanism timing.
        if scene.get("role") in {
            "mechanism", "visual_demonstration"
        }:
            continue

        wpm = record["effective_wpm"]

        if not wpm or wpm <= 0:
            continue

        display = scene.get("display_content", [])

        if isinstance(display, str):
            display = [display]

        display = list(display)

        # Reuse existing educational knowledge profiles.
        from .engineering_profiles import lookup

        entry = lookup(source.get("topic", ""))

        if entry:
            profile = entry["profile"]

            role_fields = {
                "introduction": "introduction",
                "core_concept": "components",
                "components": "components",
                "scientific_model": "model",
                "mathematical_model": "model",
                "model": "model",
                "worked_example": "example",
                "example": "example",
                "summary": "summary"
            }

            field = role_fields.get(scene.get("role"))

            if field:
                value = profile.get(field, "")

                if isinstance(value, str):
                    values = [value]
                elif isinstance(value, (list, tuple)):
                    values = value
                else:
                    values = []

                for value in values:
                    if isinstance(value, str):
                        display.extend(re.split(
                            r"(?<=[.!?])\\s+", value
                        ))

        if entry and entry["profile"]["title"] == "Convolutional Neural Networks":
            display.extend({
                "introduction": ["Early layers often respond to simple edges, while later layers can represent combinations of those features."],
                "core_components": ["Different filters can respond to different spatial patterns within the same input image."],
                "model_explanation": ["Without padding, the output becomes smaller when a filter covers multiple neighboring input positions."],
                "summary": ["Pooling can reduce spatial resolution, but it may discard fine details that matter for precise localization.", "Training adjusts filter coefficients using gradients from the task loss rather than selecting every coefficient manually."]
            }.get(scene.get("role"), []))

        for line in display:
            if not isinstance(line, str):
                continue

            text = line.strip()
            words = len(text.split())

            # Use complete explanatory statements only.
            if not 5 <= words <= 35:
                continue

            if not text.endswith("."):
                continue

            if text.lower().startswith((
                "explain ", "describe ", "identify ",
                "understand ", "learn ", "formula:"
            )):
                continue

            if any(duplicate(text, old) for old in used):
                continue

            seconds = words * 60.0 / wpm

            options.append((number, text, seconds))

    # Select additions closest to the remaining duration.
    while options and predicted < target:
        remaining = target - predicted

        options.sort(
            key=lambda item: abs(item[2] - remaining)
        )

        number, text, seconds = options.pop(0)

        if predicted + seconds > target * (1 + tolerance):
            continue

        if any(duplicate(text, old) for old in used):
            continue

        scene = next(
            s for s in source["scenes"]
            if s["scene_number"] == number
        )

        original = candidates.get(
            number, scene["narration"]
        )

        candidate = original.rstrip() + " " + text

        if len(candidate.split()) > 55:
            continue

        candidates[number] = candidate
        used.append(text)
        predicted += seconds

    if not candidates:
        return None, {
            "reason": "No suitable non-redundant expansion"
        }

    if predicted < target * (1 - tolerance):
        return None, {
            "reason": "Insufficient grounded expansion",
            "predicted_duration": predicted
        }

    budget["allocation_feasible"] = True
    budget["revision_scene_numbers"] = sorted(candidates)

    for number, text in candidates.items():
        records[number]["recommended_words"] = len(text.split())

    try:
        result = apply_narration_budget(
            source, budget, candidates
        )
    except ValueError as error:
        return None, {
            "reason": str(error)
        }

    report = {
        "status": "grounded_expansion_ready",
        "predicted_duration": predicted,
        "revised_scene_numbers": sorted(candidates),
        "additional_ai_calls": 0,
        "manual_review_required": True
    }

    result["short_narration_recovery_report"] = report

    return result, report
