
"""
Combined STEM 3D Animation Demo.
"""

import os

from manim import ThreeDScene, config

from animation_engine.visual_objects.stem_3d_renderer import (
    render_stem_3d,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30

config.background_color = "#101827"


class STEM3DDemo(ThreeDScene):

    def construct(self):

        model = os.environ.get(
            "STEM_3D_MODEL",
            "water",
        )

        report = render_stem_3d(

            scene=self,

            model=model,

            playback_duration=12.0,

        )

        print(

            "\nDEMO STATUS:",

            report["status"],

        )
