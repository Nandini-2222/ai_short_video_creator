
"""
Multi-Movement Scientific Rendering Context.

Connects measured narration action windows
with multiple Manim movements.

Preserves existing action boundaries.
"""

from stem_engine.action_timeline import (
    validate_action_timeline,
)

from stem_engine.action_subtimeline import (
    build_action_subtimeline,
)


class MultiActionRenderContext:

    def __init__(self, scene, timeline):

        validate_action_timeline(timeline)

        self.scene = scene
        self.timeline = timeline
        self.fps = timeline["fps"]

        self.origin = scene.renderer.time

        self.action_cursor = 0
        self.movement_cursor = 0

        self.active_action = None
        self.active_subtimeline = None

        self.action_reports = []
        self.movement_reports = []

    def elapsed_frames(self):

        return round(
            (self.scene.renderer.time - self.origin)
            * self.fps
        )

    def begin_action(self, action_id, weights):

        if self.active_action is not None:
            raise ValueError(
                "Previous action is still active."
            )

        if self.action_cursor >= self.timeline["action_count"]:
            raise ValueError(
                "No remaining scientific actions."
            )

        action = self.timeline["actions"][
            self.action_cursor
        ]

        if action["action_id"] != action_id:
            raise ValueError(
                f"Unexpected action: {action_id}"
            )

        actual_start = self.elapsed_frames()

        if abs(
            actual_start - action["start_frame"]
        ) > 1:
            raise ValueError(
                "Action start boundary mismatch."
            )

        subtimeline = build_action_subtimeline(
            self.timeline,
            action_id,
            weights,
        )

        self.active_action = action

        self.active_subtimeline = subtimeline

        self.action_actual_start = actual_start

        self.movement_cursor = 0
        self.movement_reports = []

        print(
            "[MULTI ACTION]",
            action_id,
            "| Movements:",
            len(weights),
        )

    def execute_movement(self, *animations):

        if self.active_action is None:
            raise ValueError(
                "No active scientific action."
            )

        movements = self.active_subtimeline[
            "movements"
        ]

        if self.movement_cursor >= len(movements):
            raise ValueError(
                "Unexpected extra movement."
            )

        movement = movements[
            self.movement_cursor
        ]

        actual_start = self.elapsed_frames()

        start_error = abs(
            actual_start - movement["start_frame"]
        )

        if start_error > 1:
            raise ValueError(
                "Movement start boundary mismatch."
            )

        remaining = (
            movement["end_frame"]
            - actual_start
        )

        if remaining <= 0:
            raise ValueError(
                "Movement frame budget exhausted."
            )

        duration = remaining / self.fps

        if animations:

            self.scene.play(
                *animations,
                run_time=duration,
            )

        else:

            self.scene.wait(duration)

        actual_end = self.elapsed_frames()

        end_error = abs(
            actual_end - movement["end_frame"]
        )

        if end_error > 1:
            raise ValueError(
                "Movement end boundary mismatch."
            )

        self.movement_reports.append({
            "movement_number": (
                self.movement_cursor + 1
            ),
            "expected_start_frame": (
                movement["start_frame"]
            ),
            "actual_start_frame": actual_start,
            "expected_end_frame": (
                movement["end_frame"]
            ),
            "actual_end_frame": actual_end,
            "start_error_frames": start_error,
            "end_error_frames": end_error,
        })

        self.movement_cursor += 1

    def finish_action(self):

        if self.active_action is None:
            raise ValueError(
                "No active action to finish."
            )

        if self.movement_cursor != (
            self.active_subtimeline["movement_count"]
        ):
            raise ValueError(
                "Action movements are incomplete."
            )

        action = self.active_action

        actual_end = self.elapsed_frames()

        start_error = abs(
            self.action_actual_start
            - action["start_frame"]
        )

        end_error = abs(
            actual_end - action["end_frame"]
        )

        if start_error > 1 or end_error > 1:
            raise ValueError(
                "Scientific action boundary mismatch."
            )

        self.action_reports.append({
            "action_id": action["action_id"],
            "expected_start_frame": (
                action["start_frame"]
            ),
            "actual_start_frame": (
                self.action_actual_start
            ),
            "expected_end_frame": (
                action["end_frame"]
            ),
            "actual_end_frame": actual_end,
            "start_error_frames": start_error,
            "end_error_frames": end_error,
            "movement_count": (
                self.movement_cursor
            ),
            "movements": self.movement_reports.copy(),
        })

        print(
            "[ACTION COMPLETED]",
            action["action_id"],
            "| Boundary error:",
            max(start_error, end_error),
        )

        self.action_cursor += 1

        self.active_action = None
        self.active_subtimeline = None

    def get_synchronization_report(self):

        if self.active_action is not None:
            raise ValueError(
                "An action is still active."
            )

        if self.action_cursor != (
            self.timeline["action_count"]
        ):
            raise ValueError(
                "Scientific rendering is incomplete."
            )

        actual_frames = self.elapsed_frames()

        expected_frames = self.timeline[
            "total_frames"
        ]

        if abs(actual_frames - expected_frames) > 1:
            raise ValueError(
                "Final frame count mismatch."
            )

        errors = []

        for action in self.action_reports:

            errors.extend([
                action["start_error_frames"],
                action["end_error_frames"],
            ])

            for movement in action["movements"]:

                errors.extend([
                    movement["start_error_frames"],
                    movement["end_error_frames"],
                ])

        return {
            "status": "action_rendering_completed",
            "action_count": self.action_cursor,
            "movement_count": sum(
                action["movement_count"]
                for action in self.action_reports
            ),
            "expected_frames": expected_frames,
            "actual_frames": actual_frames,
            "maximum_boundary_error_frames": max(
                errors,
                default=0,
            ),
            "actions": self.action_reports,
            "additional_ai_calls": 0,
        }
