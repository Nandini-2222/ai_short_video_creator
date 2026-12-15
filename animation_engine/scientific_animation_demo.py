from manim import *

from animation_engine.visual_objects.dna_renderer import (
    render_dna_replication,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30


class ScientificAnimationDemo(Scene):

    def construct(self):

        title = Text(
            "DNA Replication",
            font_size=36,
            color=BLUE_B,
        )

        title.to_edge(UP, buff=0.5)

        self.add(title)

        result = render_dna_replication(
            scene=self,
            sequence="ATCGAT",
            playback_duration=15,
        )

        print("\n===== SCIENTIFIC RESULT =====")

        for key, value in result.items():
            print(f"{key}: {value}")