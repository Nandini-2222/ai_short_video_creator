import math

from .duration_controller import (
    analyze_duration,
    positive_number,
)


def build_narration_budget(
    voice_package,
    tolerance=0.05,
    minimum_scene_seconds=5.0,
    minimum_words=8,
):

    analysis = analyze_duration(
        voice_package,
        tolerance=tolerance,
    )

    minimum_seconds = positive_number(
        minimum_scene_seconds,
        "minimum scene duration",
    )

    if type(minimum_words) is not int or minimum_words < 1:
        raise ValueError("Invalid minimum word count.")

    target = analysis["target_duration"]
    actual = analysis["actual_duration"]

    protected = []
    editable = []

    for scene in analysis["scenes"]:

        if scene["scientific_action_scene"]:
            protected.append(scene)
        else:
            editable.append(scene)

    protected_duration = sum(
        scene["actual_duration"]
        for scene in protected
    )

    editable_duration = sum(
        scene["actual_duration"]
        for scene in editable
    )

    available_duration = target - protected_duration

    minimum_required = (
        len(editable) * minimum_seconds
    )

    feasible = (
        available_duration >= minimum_required
    )

    requires_reduction = (
        actual > target * (1 + tolerance)
    )

    if not requires_reduction:
        feasible = True

    scale = 1.0

    if (
        requires_reduction
        and feasible
        and editable_duration > 0
    ):

        reducible_duration = sum(
            max(
                0,
                scene["actual_duration"] - minimum_seconds,
            )
            for scene in editable
        )

        if reducible_duration > 0:

            scale = max(
                0,
                min(
                    1,
                    (
                        available_duration - minimum_required
                    ) / reducible_duration,
                ),
            )

    records = []

    for scene in analysis["scenes"]:

        duration = scene["actual_duration"]
        words = scene["word_count"]

        is_protected = scene[
            "scientific_action_scene"
        ]

        if (
            is_protected
            or not requires_reduction
            or not feasible
        ):

            allocated = duration
            budget = words

        else:

            allocated = min(
                duration,
                minimum_seconds
                + max(
                    0,
                    duration - minimum_seconds,
                ) * scale,
            )

            estimated_words = math.floor(
                words * allocated / duration
            )

            budget = min(
                words,
                max(
                    minimum_words,
                    estimated_words,
                ),
            )

        reduction = words - budget

        predicted_duration = (
            duration * budget / words
        )

        records.append({
            "scene_number": scene["scene_number"],
            "scientific_action_protected": is_protected,
            "current_duration": duration,
            "allocated_duration": allocated,
            "current_words": words,
            "recommended_words": budget,
            "words_to_reduce": reduction,
            "reduction_percent": (
                reduction / words * 100
            ),
            "effective_wpm": scene["effective_wpm"],
            "requires_narration_revision": reduction > 0,
            "predicted_duration": predicted_duration,
        })

    predicted_total = sum(
        record["predicted_duration"]
        for record in records
    )

    revision_scenes = [
        record["scene_number"]
        for record in records
        if record["requires_narration_revision"]
    ]

    return {
        "status": (
            "already_within_tolerance"
            if analysis["within_tolerance"]
            else "duration_underrun"
            if not requires_reduction
            else "narration_budget_ready"
            if feasible
            else "target_requires_review"
        ),
        "target_duration": target,
        "current_duration": actual,
        "protected_duration": protected_duration,
        "editable_duration": editable_duration,
        "available_editable_duration": available_duration,
        "minimum_required_editable_duration": minimum_required,
        "allocation_feasible": feasible,
        "predicted_duration": predicted_total,
        "predicted_within_tolerance": (
            abs(predicted_total - target) / target
            <= tolerance
        ),
        "current_total_words": sum(
            record["current_words"]
            for record in records
        ),
        "recommended_total_words": sum(
            record["recommended_words"]
            for record in records
        ),
        "total_words_to_reduce": sum(
            record["words_to_reduce"]
            for record in records
        ),
        "protected_scene_numbers": [
            scene["scene_number"]
            for scene in protected
        ],
        "revision_scene_numbers": revision_scenes,
        "scenes": records,
        "narration_modified": False,
        "actual_duration_verified": False,
        "additional_ai_calls": 0,
    }
