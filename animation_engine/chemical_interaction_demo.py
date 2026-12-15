
"""
Reusable Chemical Interaction Demo.
"""

import os

from manim import Scene, config

from animation_engine.visual_objects.chemical_interaction_renderer import (
    render_chemical_interaction,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30

config.background_color = "#101827"


class ChemicalInteractionDemo(Scene):

    def construct(self):

        interaction_name = os.environ.get(
            "CHEMICAL_INTERACTION",
            "NaCl",
        )

        report = render_chemical_interaction(
            scene=self,
            interaction_name=interaction_name,
            playback_duration=12.0,
        )

        print(
            "\nDEMO STATUS:",
            report["status"],
        )
