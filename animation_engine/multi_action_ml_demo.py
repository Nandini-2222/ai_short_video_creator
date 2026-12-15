
"""
Combined ML scientific synchronization demo.
"""

import json

from pathlib import Path

from manim import Scene, config

from stem_engine.action_timeline import (
    build_action_timeline,
)

from animation_engine.multi_action_ml_renderer import (
    render_multi_action_ml,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8.0

config.frame_rate = 30


REPORT_DIR = Path(
    "outputs/multi_action_ml_test"
)

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


def run_model(
    scene,
    model,
    actions,
):

    timeline = build_action_timeline(

        [
            {
                "action_id": action_id,
                "duration_seconds": duration,
            }

            for action_id, duration in actions
        ],

        fps=30,

    )

    report = render_multi_action_ml(
        scene,
        model,
        timeline,
    )

    synchronization = report[
        "action_synchronization_report"
    ]

    assert synchronization["action_count"] == len(
        actions
    )

    assert synchronization[
        "maximum_boundary_error_frames"
    ] <= 1

    assert synchronization["actual_frames"] == (
        timeline["total_frames"]
    )

    report_path = (
        REPORT_DIR / f"{model}_report.json"
    )

    report_path.write_text(
        json.dumps(
            report,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("Report:", report_path)

    print("STATUS: ML_ACTION_RENDER_PASSED")


class NeuralNetworkActionDemo(Scene):

    def construct(self):

        run_model(

            self,

            "neural_network",

            [
                ("input", 3.27),
                ("hidden", 5.43),
                ("output", 4.81),
                ("prediction", 3.59),
            ],

        )


class LinearRegressionActionDemo(Scene):

    def construct(self):

        run_model(

            self,

            "linear_regression",

            [
                ("initialize", 3.27),
                ("training", 7.82),
                ("result", 4.19),
            ],

        )
