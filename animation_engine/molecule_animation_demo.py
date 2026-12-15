
"""
Dynamic Molecular Animation Demo.

Selects a supported molecule through an
environment variable and renders it.
"""

import os

from manim import Scene, config

from animation_engine.visual_objects.molecule_renderer import (
    render_molecule_animation,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30

config.background_color = "#101827"


class MoleculeAnimationDemo(Scene):

    def construct(self):

        molecule_name = os.environ.get(
            "MOLECULE_NAME",
            "water",
        )

        report = render_molecule_animation(
            scene=self,
            molecule_name=molecule_name,
            playback_duration=10.0,
        )

        print(
            "\nDEMO STATUS:",
            report["status"],
        )
