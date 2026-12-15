
"""
Combined Machine Learning Animation Demo.
"""

import os

from manim import Scene, config

from animation_engine.visual_objects.ml_renderer import (
    render_ml_animation,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30

config.background_color = "#101827"


class MLAnimationDemo(Scene):

    def construct(self):

        model = os.environ.get(
            "ML_MODEL",
            "neural_network",
        )

        report = render_ml_animation(
            scene=self,
            model=model,
            playback_duration=12.0,
        )

        print(
            "\nDEMO STATUS:",
            report["status"],
        )
