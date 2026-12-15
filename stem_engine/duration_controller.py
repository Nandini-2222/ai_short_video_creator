import math


DEFAULT_TOLERANCE = 0.05

MIN_VOICE_RATE = 120
MAX_VOICE_RATE = 210

MAX_RATE_CHANGE = 0.20


def positive_number(value, name):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value <= 0
    ):
        raise ValueError(f"Invalid {name}.")

    return float(value)


def calculate_word_budget(
    duration_seconds,
    effective_wpm=115,
    segment_count=1,
    pause_seconds=0.35,
):

    duration = positive_number(
        duration_seconds,
        "duration",
    )

    wpm = positive_number(
        effective_wpm,
        "effective WPM",
    )

    if type(segment_count) is not int or segment_count < 1:
        raise ValueError("Invalid segment count.")

    if (
        isinstance(pause_seconds, bool)
        or not isinstance(pause_seconds, (int, float))
        or not math.isfinite(pause_seconds)
        or pause_seconds < 0
    ):
        raise ValueError("Invalid pause duration.")

    available = max(
        0,
        duration - segment_count * pause_seconds,
    )

    return math.floor(available * wpm / 60)


def analyze_duration(
    package,
    tolerance=DEFAULT_TOLERANCE,
):

    if (
        isinstance(tolerance, bool)
        or not isinstance(tolerance, (int, float))
        or not math.isfinite(tolerance)
        or not 0 < tolerance < 1
    ):
        raise ValueError("Invalid duration tolerance.")

    target = positive_number(
        package.get("target_duration"),
        "target duration",
    )

    scenes = package.get("scenes")

    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Scenes are required.")

    records = []

    for number, scene in enumerate(scenes, start=1):

        if scene.get("scene_number") != number:
            raise ValueError("Invalid scene order.")

        planned = positive_number(
            scene.get("estimated_duration"),
            "planned scene duration",
        )

        actual = positive_number(
            scene.get("duration_seconds"),
            "actual scene duration",
        )

        narration = scene.get("narration", "")

        if not isinstance(narration, str) or not narration.strip():
            raise ValueError("Missing narration.")

        words = len(narration.split())

        segments = max(
            1,
            len(scene.get("narration_segments") or []),
        )

        deviation = (actual - planned) / planned

        records.append({
            "scene_number": number,
            "planned_duration": planned,
            "actual_duration": actual,
            "difference_seconds": actual - planned,
            "deviation_percent": deviation * 100,
            "word_count": words,
            "effective_wpm": words * 60 / actual,
            "segment_count": segments,
            "scientific_action_scene": bool(
                scene.get("action_narration_ready")
            ),
            "within_tolerance": (
                abs(deviation) <= tolerance
            ),
            "recommended_word_budget": (
                calculate_word_budget(
                    planned,
                    effective_wpm=115,
                    segment_count=segments,
                )
            ),
        })

    planned_total = sum(
        item["planned_duration"]
        for item in records
    )

    if not math.isclose(
        planned_total,
        target,
        abs_tol=0.001,
        rel_tol=0,
    ):
        raise ValueError("Planned duration mismatch.")

    actual_total = sum(
        item["actual_duration"]
        for item in records
    )

    if package.get("actual_duration") is not None:

        measured_total = positive_number(
            package["actual_duration"],
            "combined audio duration",
        )

        if abs(measured_total - actual_total) > 0.05:
            raise ValueError("Combined audio duration mismatch.")

        actual_total = measured_total

    deviation = (actual_total - target) / target

    total_words = sum(
        item["word_count"]
        for item in records
    )

    within_tolerance = abs(deviation) <= tolerance

    return {
        "status": "duration_analysis_ready",
        "target_duration": target,
        "actual_duration": actual_total,
        "difference_seconds": actual_total - target,
        "deviation_percent": deviation * 100,
        "tolerance_percent": tolerance * 100,
        "within_tolerance": within_tolerance,
        "total_words": total_words,
        "effective_wpm": (
            total_words * 60 / actual_total
        ),
        "scenes": records,
        "over_budget_scenes": [
            item["scene_number"]
            for item in records
            if item["deviation_percent"] > tolerance * 100
        ],
        "under_budget_scenes": [
            item["scene_number"]
            for item in records
            if item["deviation_percent"] < -tolerance * 100
        ],
        "additional_ai_calls": 0,
    }


def recommend_voice_rate(
    current_rate,
    actual_duration,
    target_duration,
    tolerance=DEFAULT_TOLERANCE,
):

    rate = positive_number(
        current_rate,
        "voice rate",
    )

    actual = positive_number(
        actual_duration,
        "actual duration",
    )

    target = positive_number(
        target_duration,
        "target duration",
    )

    if not MIN_VOICE_RATE <= rate <= MAX_VOICE_RATE:
        raise ValueError("Voice rate outside supported range.")

    if (
        isinstance(tolerance, bool)
        or not isinstance(tolerance, (int, float))
        or not math.isfinite(tolerance)
        or not 0 < tolerance < 1
    ):
        raise ValueError("Invalid tolerance.")

    ratio = actual / target

    if abs(ratio - 1) <= tolerance:

        return {
            "current_rate": rate,
            "recommended_rate": round(rate),
            "requires_regeneration": False,
            "method": "already_within_tolerance",
            "predicted_duration": actual,
            "predicted_within_tolerance": True,
        }

    lower = max(
        MIN_VOICE_RATE,
        math.ceil(rate * (1 - MAX_RATE_CHANGE)),
    )

    upper = min(
        MAX_VOICE_RATE,
        math.floor(rate * (1 + MAX_RATE_CHANGE)),
    )

    recommended = max(
        lower,
        min(upper, round(rate * ratio)),
    )

    predicted = actual * rate / recommended

    return {
        "current_rate": rate,
        "recommended_rate": recommended,
        "requires_regeneration": recommended != rate,
        "method": "bounded_voice_rate_estimation",
        "predicted_duration": predicted,
        "predicted_within_tolerance": (
            abs(predicted - target) / target <= tolerance
        ),
        "actual_duration_verified": False,
        "narration_modified": False,
        "scientific_actions_modified": False,
        "additional_ai_calls": 0,
    }
