
"""
Action-synchronized machine learning renderer.

Reuses existing scientific calculations and
visual animations with measured action timing.
"""

import math

from manim import config

from animation_engine.visual_objects.ml_renderer import (
    RenderContext,
    render_neural_network,
    render_linear_regression,
)

from animation_engine.multi_action_render_context import (
    MultiActionRenderContext,
)


ML_ACTION_CONFIG = {

    "neural_network": {

        "title": "Artificial Neural Network",

        "renderer": render_neural_network,

        "actions": [

            (
                "input",
                [0.15, 0.20],
                [3, 1],
            ),

            (
                "hidden",
                [0.40, 0.52],
                [5, 3],
            ),

            (
                "output",
                [0.72, 0.84],
                [5, 3],
            ),

            (
                "prediction",
                [0.92, 1.0],
                [1, 1],
            ),

        ],

    },

    "linear_regression": {

        "title": "Linear Regression Training",

        "renderer": render_linear_regression,

        "actions": [

            (
                "initialize",
                [0.20],
                [1],
            ),

            (
                "training",
                [
                    0.20 + 0.65 * (i + 1) / 10
                    for i in range(10)
                ],
                [1] * 10,
            ),

            (
                "result",
                [0.94, 1.0],
                [3, 2],
            ),

        ],

    },

}


class MultiActionMLContext(RenderContext):

    def __init__(
        self,
        scene,
        model,
        timeline,
    ):

        if model not in ML_ACTION_CONFIG:
            raise ValueError(
                f"Unsupported action model: {model}"
            )

        if float(config.frame_rate) != timeline["fps"]:
            raise ValueError(
                "Timeline and renderer FPS mismatch."
            )

        settings = ML_ACTION_CONFIG[model]

        expected_ids = [
            item[0]
            for item in settings["actions"]
        ]

        actual_ids = [
            item["action_id"]
            for item in timeline["actions"]
        ]

        if expected_ids != actual_ids:
            raise ValueError(
                "Scientific action order mismatch."
            )

        super().__init__(
            scene,
            settings["title"],
            timeline["animation_duration"],
        )

        self.action_config = settings["actions"]

        self.sync_context = MultiActionRenderContext(
            scene,
            timeline,
        )

        self.group_cursor = 0
        self.step_cursor = 0

    def execute_step(
        self,
        fraction,
        *animations,
    ):

        if self.group_cursor >= len(
            self.action_config
        ):
            raise ValueError(
                "Unexpected extra animation step."
            )

        action_id, boundaries, weights = (
            self.action_config[self.group_cursor]
        )

        expected = boundaries[self.step_cursor]

        if not math.isclose(
            fraction,
            expected,
            abs_tol=0.000001,
        ):
            raise ValueError(
                f"Unexpected animation boundary: "
                f"{fraction}; expected {expected}"
            )

        if self.step_cursor == 0:

            self.sync_context.begin_action(
                action_id,
                weights,
            )

        self.sync_context.execute_movement(
            *animations
        )

        self.step_cursor += 1

        if self.step_cursor == len(boundaries):

            self.sync_context.finish_action()

            self.group_cursor += 1
            self.step_cursor = 0

    def play_until(
        self,
        fraction,
        *animations,
    ):

        if not animations:
            raise ValueError(
                "Animation objects required."
            )

        self.execute_step(
            fraction,
            *animations,
        )

    def finish(self, fraction=1.0):

        self.execute_step(fraction)

    def get_synchronization_report(self):

        if self.group_cursor != len(
            self.action_config
        ):
            raise ValueError(
                "ML action rendering incomplete."
            )

        return (
            self.sync_context
            .get_synchronization_report()
        )


def render_multi_action_ml(
    scene,
    model,
    timeline,
):

    context = MultiActionMLContext(
        scene,
        model,
        timeline,
    )

    renderer = ML_ACTION_CONFIG[model]["renderer"]

    scientific_result = renderer(context)

    synchronization = (
        context.get_synchronization_report()
    )

    report = {

        "status": "ml_render_completed",

        **scientific_result,

        "action_synchronization_report":
            synchronization,

        "additional_ai_calls": 0,

    }

    print("\n[ML ACTION RENDER REPORT]")

    print("Model:", model)

    print(
        "Actions:",
        synchronization["action_count"],
    )

    print(
        "Movements:",
        synchronization["movement_count"],
    )

    print(
        "Expected frames:",
        synchronization["expected_frames"],
    )

    print(
        "Actual frames:",
        synchronization["actual_frames"],
    )

    print(
        "Maximum boundary error:",
        synchronization[
            "maximum_boundary_error_frames"
        ],
    )

    return report
