
import json

from pathlib import Path

from manim import Scene, config

from animation_engine.multi_action_physics_renderer import (
    render_multi_action_physics,
)

from stem_engine.scientific_action_registry import (
    get_scientific_actions,
)

from stem_engine.action_timeline import (
    build_action_timeline,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30
config.background_color = "#101827"


class PhysicsActionDemo(Scene):

    model = None

    parameters = None

    def construct(self):

        actions = get_scientific_actions(
            "physics",
            self.model,
        )

        if not actions:
            raise ValueError(
                f"No actions registered for {self.model}"
            )

        durations = [
            3.27,
            4.13,
            3.81,
            4.29,
            3.53,
        ]

        timeline = build_action_timeline(
            [
                {
                    "action_id": action["action_id"],
                    "label": action["label"],
                    "duration_seconds": durations[index],
                }
                for index, action in enumerate(actions)
            ],
            fps=30,
        )

        report = render_multi_action_physics(
            scene=self,
            model=self.model,
            timeline=timeline,
            parameters=self.parameters,
        )

        report["timeline"] = timeline

        output = (
            Path.home()
            / "stem_runs"
            / "phy"
            / "reports"
        )

        output.mkdir(
            parents=True,
            exist_ok=True,
        )

        report_path = (
            output
            / f"{self.model}_action_report.json"
        )

        report_path.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

        print("[REPORT]", report_path)


class FreeFallActionDemo(PhysicsActionDemo):

    model = "free_fall"


class ProjectileActionDemo(PhysicsActionDemo):

    model = "projectile_motion"


class CircularActionDemo(PhysicsActionDemo):

    model = "circular_motion"


class PendulumActionDemo(PhysicsActionDemo):

    model = "pendulum"
