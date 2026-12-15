
"""
Reusable scientific action sub-timeline.

Allocates multiple animation movements inside
a measured narration action without changing
the original action boundaries.
"""

import math

from .action_timeline import (
    validate_action_timeline,
    get_action_window,
)


def build_action_subtimeline(
    timeline,
    action_id,
    weights,
):

    validate_action_timeline(timeline)

    action = get_action_window(
        timeline,
        action_id,
    )

    if not isinstance(weights, (list, tuple)) or not weights:
        raise ValueError("Movement weights required.")

    for weight in weights:

        if (
            isinstance(weight, bool)
            or not isinstance(weight, (int, float))
            or not math.isfinite(weight)
            or weight <= 0
        ):
            raise ValueError("Invalid movement weight.")

    count = len(weights)

    available = action["frame_count"]

    if available < count:
        raise ValueError(
            "Insufficient frames for movements."
        )

    # Reserve at least one frame per movement.

    remaining = available - count

    total_weight = sum(weights)

    exact = [
        remaining * weight / total_weight
        for weight in weights
    ]

    allocated = [
        1 + math.floor(value)
        for value in exact
    ]

    leftover = available - sum(allocated)

    # Distribute remaining frames using
    # the largest remainder method.

    order = sorted(
        range(count),
        key=lambda i: (
            exact[i] - math.floor(exact[i])
        ),
        reverse=True,
    )

    for index in order[:leftover]:
        allocated[index] += 1

    fps = timeline["fps"]

    cursor = action["start_frame"]

    movements = []

    for index, frames in enumerate(
        allocated,
        start=1,
    ):

        end = cursor + frames

        movements.append({
            "movement_number": index,
            "start_frame": cursor,
            "end_frame": end,
            "frame_count": frames,
            "duration_seconds": frames / fps,
        })

        cursor = end

    if cursor != action["end_frame"]:
        raise ValueError(
            "Movement boundary mismatch."
        )

    return {
        "status": "action_subtimeline_ready",
        "action_id": action_id,
        "fps": fps,
        "movement_count": count,
        "start_frame": action["start_frame"],
        "end_frame": action["end_frame"],
        "total_frames": available,
        "movements": movements,
        "additional_ai_calls": 0,
    }
