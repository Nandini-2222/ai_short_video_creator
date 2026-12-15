
import json
from pathlib import Path

from manim import *

from animation_engine.action_scientific_renderer import (
    render_action_kmeans,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30


class ActionSyncDemo(Scene):

    def construct(self):

        path = Path(
            "outputs/adaptive_pipeline/"
            "b9bc5e1556ff/"
            "05_action_voice_test.json"
        )

        package = json.loads(
            path.read_text(encoding="utf-8")
        )

        scene_data = next(
            scene
            for scene in package["scenes"]
            if scene.get("action_narration_ready")
        )

        timeline = scene_data["action_timeline"]

        result = render_action_kmeans(
            self,
            timeline,
        )

        report = result[
            "action_synchronization_report"
        ]

        output = path.parent / "action_render_report.json"

        output.write_text(
            json.dumps(
                report,
                indent=2,
            ),
            encoding="utf-8",
        )

        print("Report saved:", output)

        print(
            "STATUS: ACTION_SYNC_RENDER_COMPLETED"
        )
