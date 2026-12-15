from copy import deepcopy
from pathlib import Path

from .duration_controller import (
    analyze_duration,
    recommend_voice_rate,
    MIN_VOICE_RATE,
    MAX_VOICE_RATE,
)

from .adaptive_segment_voice import (
    generate_adaptive_segment_voice,
)

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)


def narration_signature(package):

    return [
        (
            scene["scene_number"],
            scene["narration"],
            [
                (
                    segment["segment_number"],
                    segment["narration"],
                    deepcopy(segment["visual_reference"]),
                )
                for segment in scene["narration_segments"]
            ],
        )
        for scene in package["scenes"]
    ]


def bracketed_voice_rate(attempts, target, used_rates):
    pairs = []
    for a in attempts:
        for b in attempts:
            if a['rate'] < b['rate'] and a['actual_duration'] > target > b['actual_duration']:
                available = [r for r in range(a['rate']+1, b['rate']) if r not in used_rates]
                if available:
                    midpoint = (a['rate'] + b['rate']) / 2
                    pairs.append((b['rate']-a['rate'], min(available, key=lambda r: (abs(r-midpoint), r))))
    return min(pairs)[1] if pairs else None


def optimize_adaptive_voice_duration(
    package,
    output_dir,
    rate=165,
    voice_id=None,
    volume=1.0,
    fps=30,
    tolerance=0.05,
    max_corrections=2,
    initial_voice_package=None,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Adaptive instructions required.")

    if type(max_corrections) is not int:
        raise ValueError("Invalid correction count.")

    if not 0 <= max_corrections <= 3:
        raise ValueError("Maximum three corrections allowed.")

    if type(rate) is not int:
        raise ValueError("Voice rate must be an integer.")

    if not MIN_VOICE_RATE <= rate <= MAX_VOICE_RATE:
        raise ValueError("Unsupported voice rate.")

    source = deepcopy(package)

    signature = narration_signature(source)

    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)

    attempts = []
    used_rates = set()
    generation_count = 0

    def validate_voice(candidate):

        validate_adaptive_scene_package(candidate)

        if candidate["status"] != "adaptive_voice_ready":
            raise ValueError("Invalid voice package status.")

        if candidate["topic"] != source["topic"]:
            raise ValueError("Voice topic mismatch.")

        if candidate["target_duration"] != source["target_duration"]:
            raise ValueError("Target duration mismatch.")

        if narration_signature(candidate) != signature:
            raise ValueError("Narration or action sequence changed.")

        for scene in candidate["scenes"]:

            if not Path(scene["audio_path"]).is_file():
                raise FileNotFoundError(scene["audio_path"])

            for segment in scene["narration_segments"]:

                if not Path(segment["audio_path"]).is_file():
                    raise FileNotFoundError(segment["audio_path"])

            if scene.get("action_narration_ready"):

                timeline = scene.get("action_timeline")

                if not timeline:
                    raise ValueError("Missing action timeline.")

                expected = [
                    segment["visual_reference"]["action_id"]
                    for segment in scene["narration_segments"]
                ]

                actual = [
                    action["action_id"]
                    for action in timeline["actions"]
                ]

                if expected != actual:
                    raise ValueError("Action timeline mismatch.")

                if timeline["fps"] != fps:
                    raise ValueError("Timeline FPS mismatch.")

        if not Path(candidate["combined_audio"]).is_file():
            raise FileNotFoundError(candidate["combined_audio"])

        return analyze_duration(
            candidate,
            tolerance=tolerance,
        )

    def generate(selected_rate):

        nonlocal generation_count

        print(
            "[DURATION VOICE] Generating at rate:",
            selected_rate,
            flush=True,
        )

        candidate = generate_adaptive_segment_voice(
            source,
            output_dir=str(output),
            rate=selected_rate,
            voice_id=voice_id,
            volume=volume,
            fps=fps,
        )

        generation_count += 1

        return candidate

    if initial_voice_package is not None:

        current = deepcopy(initial_voice_package)

        if current["voice_package"]["rate"] != rate:
            raise ValueError("Initial voice rate mismatch.")

        if current["voice_package"].get("voice_id", "") != (voice_id or ""):
            raise ValueError("Initial voice ID mismatch.")

        if current["voice_package"].get("volume") != volume:
            raise ValueError("Initial voice volume mismatch.")

        print("[DURATION VOICE] Reusing existing audio.")

    else:

        current = generate(rate)

    analysis = validate_voice(current)

    best = current
    best_analysis = analysis

    current_rate = rate
    used_rates.add(current_rate)

    attempts.append({
        "attempt": 0,
        "rate": current_rate,
        "actual_duration": analysis["actual_duration"],
        "deviation_percent": analysis["deviation_percent"],
        "within_tolerance": analysis["within_tolerance"],
        "reused_existing_audio": initial_voice_package is not None,
    })

    for number in range(1, max_corrections + 1):

        if best_analysis["within_tolerance"]:
            break

        recommendation = recommend_voice_rate(
            current_rate,
            analysis["actual_duration"],
            analysis["target_duration"],
            tolerance=tolerance,
        )

        next_rate = recommendation["recommended_rate"]

        # RATE_PLATEAU_AWARE_V1
        # Detect equivalent effective speech rates.
        if len(attempts) >= 2:

            previous = attempts[-2]
            latest = attempts[-1]

            plateau = (
                previous["rate"] != latest["rate"]
                and abs(
                    previous["actual_duration"]
                    - latest["actual_duration"]
                ) <= 0.01
            )

            if plateau:

                direction = (
                    1
                    if analysis["actual_duration"]
                    > analysis["target_duration"]
                    else -1
                )

                step = max(
                    8,
                    abs(
                        latest["rate"] - previous["rate"]
                    ),
                )

                next_rate = (
                    max(next_rate, current_rate + step)
                    if direction > 0
                    else min(next_rate, current_rate - step)
                )

                next_rate = max(
                    MIN_VOICE_RATE,
                    min(MAX_VOICE_RATE, next_rate),
                )

                print(
                    "[DURATION VOICE] Rate plateau detected.",
                    "Trying distinct rate:", next_rate,
                    flush=True,
                )

        # BRACKETED_RATE_SEARCH_V1
        bracket_rate = bracketed_voice_rate(attempts, analysis["target_duration"], used_rates)
        if bracket_rate is not None:
            next_rate = bracket_rate
            print("[DURATION VOICE] Bracketed rate search:", next_rate, flush=True)

        # Preserve natural narration speed.
        next_rate = max(
            MIN_VOICE_RATE,
            min(MAX_VOICE_RATE, next_rate)
        )

        if next_rate in used_rates:
            break

        used_rates.add(next_rate)

        candidate = generate(next_rate)

        candidate_analysis = validate_voice(candidate)

        attempts.append({
            "attempt": number,
            "rate": next_rate,
            "actual_duration": candidate_analysis["actual_duration"],
            "deviation_percent": candidate_analysis["deviation_percent"],
            "within_tolerance": candidate_analysis["within_tolerance"],
            "reused_existing_audio": False,
        })

        print(
            "[DURATION VOICE]",
            "| Rate:", next_rate,
            "| Actual:", round(candidate_analysis["actual_duration"], 3),
            "| Deviation:", round(candidate_analysis["deviation_percent"], 2),
            flush=True,
        )

        if abs(candidate_analysis["difference_seconds"]) < abs(
            best_analysis["difference_seconds"]
        ):

            best = candidate
            best_analysis = candidate_analysis

        current = candidate
        analysis = candidate_analysis
        current_rate = next_rate

    result = deepcopy(best)

    result["duration_optimization_report"] = {
        "status": (
            "within_tolerance"
            if best_analysis["within_tolerance"]
            else "requires_narration_budget_review"
        ),
        "target_duration": best_analysis["target_duration"],
        "initial_duration": attempts[0]["actual_duration"],
        "optimized_duration": best_analysis["actual_duration"],
        "deviation_percent": best_analysis["deviation_percent"],
        "tolerance_percent": tolerance * 100,
        "within_tolerance": best_analysis["within_tolerance"],
        "selected_voice_rate": result["voice_package"]["rate"],
        "attempts": attempts,
        "voice_generations": generation_count,
        "narration_preserved": True,
        "scientific_action_sequence_preserved": True,
        "audio_playback_speed_modified": False,
        "additional_ai_calls": 0,
        "video_renders": 0,
        "manual_voice_quality_verified": False,
        "duration_analysis": best_analysis,
    }

    validate_adaptive_scene_package(result)

    return result
