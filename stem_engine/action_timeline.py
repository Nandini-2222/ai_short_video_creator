
"""
Reusable Action Timeline Engine.

Converts measured narration durations into
frame-aligned animation action windows.

Independent of AI models and rendering libraries.
"""

import math


# ==========================================
# 1. Validate duration
# ==========================================

def validate_duration(value):

    if isinstance(value, bool):
        raise ValueError("Invalid duration.")

    if not isinstance(value, (int, float)):
        raise ValueError("Duration must be numeric.")

    if not math.isfinite(value) or value <= 0:
        raise ValueError("Duration must be positive.")

    return float(value)


# ==========================================
# 2. Build action timeline
# ==========================================

def build_action_timeline(actions, fps=30):

    if (
        isinstance(fps, bool)
        or not isinstance(fps, int)
        or fps <= 0
    ):
        raise ValueError("Invalid frame rate.")

    if not isinstance(actions, list) or not actions:
        raise ValueError("Actions are required.")

    timeline = []

    elapsed_audio = 0.0
    previous_frame = 0
    used_ids = set()

    for index, action in enumerate(actions, start=1):

        action_id = action.get("action_id")

        if (
            not isinstance(action_id, str)
            or not action_id.strip()
        ):
            raise ValueError("Missing action ID.")

        if action_id in used_ids:
            raise ValueError("Duplicate action ID.")

        used_ids.add(action_id)

        duration = validate_duration(
            action["duration_seconds"]
        )

        audio_start = elapsed_audio
        elapsed_audio += duration

        end_frame = round(elapsed_audio * fps)

        frame_count = end_frame - previous_frame

        if frame_count < 1:
            raise ValueError(
                f"Insufficient frames for {action_id}"
            )

        timeline.append({
            "action_number": index,
            "action_id": action_id,
            "label": action.get("label", action_id),
            "audio_start_time": audio_start,
            "audio_end_time": elapsed_audio,
            "audio_duration": duration,
            "start_frame": previous_frame,
            "end_frame": end_frame,
            "frame_count": frame_count,
            "start_time": previous_frame / fps,
            "end_time": end_frame / fps,
            "animation_duration": frame_count / fps,
        })

        previous_frame = end_frame

    result = {
        "status": "action_timeline_ready",
        "fps": fps,
        "action_count": len(timeline),
        "total_frames": previous_frame,
        "audio_duration": elapsed_audio,
        "animation_duration": previous_frame / fps,
        "duration_difference": abs(
            previous_frame / fps - elapsed_audio
        ),
        "actions": timeline,
        "additional_ai_calls": 0,
        "renderer_synchronization_verified": False,
    }

    validate_action_timeline(result)

    return result


# ==========================================
# 3. Validate generated timeline
# ==========================================

def validate_action_timeline(timeline):

    fps = timeline["fps"]
    previous_frame = 0

    if len(timeline["actions"]) != timeline["action_count"]:
        raise ValueError("Action count mismatch.")

    for index, action in enumerate(
        timeline["actions"],
        start=1
    ):

        if action["action_number"] != index:
            raise ValueError("Invalid action order.")

        if action["start_frame"] != previous_frame:
            raise ValueError("Timeline gap or overlap.")

        if action["end_frame"] <= action["start_frame"]:
            raise ValueError("Invalid action frame range.")

        if action["frame_count"] != (
            action["end_frame"] - action["start_frame"]
        ):
            raise ValueError("Invalid frame count.")

        boundary_error = abs(
            action["end_frame"] / fps
            - action["audio_end_time"]
        )

        if boundary_error > 0.5 / fps + 1e-9:
            raise ValueError("Audio boundary mismatch.")

        previous_frame = action["end_frame"]

    if previous_frame != timeline["total_frames"]:
        raise ValueError("Total frame mismatch.")

    if timeline["duration_difference"] > 0.5 / fps + 1e-9:
        raise ValueError("Timeline duration mismatch.")

    return True


# ==========================================
# 4. Retrieve specific action
# ==========================================

def get_action_window(timeline, action_id):

    for action in timeline["actions"]:

        if action["action_id"] == action_id:
            return action.copy()

    raise KeyError(
        f"Unknown animation action: {action_id}"
    )


# ==========================================
# 5. Allocate internal movement boundaries
# ==========================================

def get_action_boundary(
    timeline,
    action_id,
    fraction=1.0
):

    if (
        isinstance(fraction, bool)
        or not isinstance(fraction, (int, float))
        or not math.isfinite(fraction)
        or not 0 <= fraction <= 1
    ):
        raise ValueError("Invalid action fraction.")

    action = get_action_window(
        timeline,
        action_id
    )

    return action["start_frame"] + round(
        action["frame_count"] * fraction
    )
