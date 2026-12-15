
"""
Action-aware rendering context.

Reuses the existing RenderContext while controlling
animation boundaries using measured narration timings.
"""

from stem_engine.action_timeline import (
    validate_action_timeline,
)

from animation_engine.visual_objects.ml_renderer import (
    RenderContext,
)


class ActionRenderContext(RenderContext):

    def __init__(
        self,
        scene,
        title,
        timeline,
        legacy_boundaries,
    ):

        validate_action_timeline(timeline)

        super().__init__(
            scene,
            title,
            timeline["animation_duration"],
        )

        if self.fps != timeline["fps"]:
            raise ValueError("Frame rate mismatch.")

        self.timeline = timeline
        self.legacy_boundaries = legacy_boundaries
        self.action_cursor = 0
        self.action_reports = []

        if len(legacy_boundaries) != timeline["action_count"]:
            raise ValueError("Action mapping count mismatch.")

        expected_ids = [
            item["action_id"]
            for item in timeline["actions"]
        ]

        mapped_ids = [
            item[0]
            for item in legacy_boundaries
        ]

        if expected_ids != mapped_ids:
            raise ValueError("Action mapping order mismatch.")

    def elapsed_frames(self):

        return round(
            (self.scene.renderer.time - self.start)
            * self.fps
        )

    def play_until(self, fraction, *animations):

        if self.action_cursor >= self.timeline["action_count"]:
            raise ValueError("Unexpected extra animation.")

        action = self.timeline["actions"][
            self.action_cursor
        ]

        action_id, expected_fraction = (
            self.legacy_boundaries[self.action_cursor]
        )

        if abs(fraction - expected_fraction) > 0.000001:
            raise ValueError(
                f"Unexpected renderer boundary: {action_id}"
            )

        actual_start = self.elapsed_frames()

        if abs(actual_start - action["start_frame"]) > 1:
            raise ValueError(
                f"Action start mismatch: {action_id}"
            )

        remaining = action["end_frame"] - actual_start

        if remaining <= 0:
            raise ValueError("Action frame budget exhausted.")

        self.scene.play(
            *animations,
            run_time=remaining / self.fps,
        )

        actual_end = self.elapsed_frames()

        start_error = abs(
            actual_start - action["start_frame"]
        )

        end_error = abs(
            actual_end - action["end_frame"]
        )

        report = {
            "action_id": action_id,
            "expected_start_frame": action["start_frame"],
            "actual_start_frame": actual_start,
            "expected_end_frame": action["end_frame"],
            "actual_end_frame": actual_end,
            "start_error_frames": start_error,
            "end_error_frames": end_error,
        }

        self.action_reports.append(report)

        print(
            "[ACTION SYNC]",
            action_id,
            "| Expected:",
            action["start_frame"],
            "->",
            action["end_frame"],
            "| Actual:",
            actual_start,
            "->",
            actual_end,
        )

        if start_error > 1 or end_error > 1:
            raise ValueError(
                f"Synchronization mismatch: {action_id}"
            )

        self.action_cursor += 1

    def finish(self, fraction=1.0):

        if self.action_cursor != self.timeline["action_count"]:
            raise ValueError("Not all actions were rendered.")

        remaining = (
            self.timeline["total_frames"]
            - self.elapsed_frames()
        )

        if remaining > 0:
            self.scene.wait(remaining / self.fps)

        if abs(
            self.elapsed_frames()
            - self.timeline["total_frames"]
        ) > 1:
            raise ValueError("Final frame count mismatch.")

    def get_synchronization_report(self):

        if self.action_cursor != self.timeline["action_count"]:
            raise ValueError("Incomplete action rendering.")

        return {
            "status": "action_rendering_completed",
            "action_count": self.action_cursor,
            "expected_frames": self.timeline["total_frames"],
            "actual_frames": self.elapsed_frames(),
            "maximum_boundary_error_frames": max(
                max(
                    item["start_error_frames"],
                    item["end_error_frames"],
                )
                for item in self.action_reports
            ),
            "actions": self.action_reports,
            "additional_ai_calls": 0,
        }
