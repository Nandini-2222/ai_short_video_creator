
from manim import *

from animation_engine.visual_objects.biology import (
    create_plant,
    create_sun,
    create_water_droplet,
    create_gas_particle,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30
config.background_color = "#101827"


class BiologicalObjectsDemo(Scene):

    def construct(self):

        title = Text(
            "Photosynthesis",
            font_size=36,
            color=BLUE,
        )

        title.to_edge(UP, buff=0.4)

        plant = create_plant(scale=1.0)

        plant["group"].move_to(
            DOWN * 0.65
        )

        sun = create_sun()

        sun.move_to(
            UP * 2.0 + LEFT * 1.25
        )

        carbon_dioxide = create_gas_particle(
            label="CO2",
            color=WHITE,
        )

        carbon_dioxide.move_to(
            UP * 1.7 + RIGHT * 1.35
        )

        water = create_water_droplet()

        water.move_to(
            DOWN * 2.25 + LEFT * 1.6
        )

        self.play(
            FadeIn(title),
            FadeIn(plant["group"]),
            run_time=1,
        )

        self.play(
            FadeIn(sun),
            FadeIn(carbon_dioxide),
            FadeIn(water),
            run_time=0.8,
        )

        # 1. Light travels towards a leaf.

        light_path = Arrow(
            sun.get_bottom(),
            plant["leaves"][0].get_top(),
            buff=0.12,
            color=YELLOW,
            stroke_width=3,
        )

        caption = Text(
            "Light provides energy",
            font_size=24,
            color=YELLOW,
        )

        caption.to_edge(DOWN, buff=0.5)

        self.play(
            GrowArrow(light_path),
            FadeIn(caption),
            run_time=1,
        )

        light_particle = Dot(
            light_path.get_start(),
            color=YELLOW,
            radius=0.07,
        )

        self.play(
            MoveAlongPath(
                light_particle,
                light_path,
            ),
            run_time=1.5,
            rate_func=linear,
        )

        self.play(
            Indicate(
                plant["leaves"][0],
                color=YELLOW,
            ),
            FadeOut(light_particle),
            run_time=0.8,
        )

        # 2. Carbon dioxide enters a leaf.

        new_caption = Text(
            "Leaves absorb carbon dioxide",
            font_size=22,
            color=WHITE,
        )

        new_caption.move_to(caption)

        self.play(
            Transform(caption, new_caption),
            FadeOut(light_path),
            run_time=0.5,
        )

        self.play(
            carbon_dioxide.animate.move_to(
                plant["leaves"][1].get_center()
            ),
            run_time=1.8,
        )

        self.play(
            FadeOut(carbon_dioxide),
            run_time=0.4,
        )

        # 3. Water is absorbed by the roots.

        new_caption = Text(
            "Roots absorb water",
            font_size=24,
            color=BLUE,
        )

        new_caption.move_to(caption)

        self.play(
            Transform(caption, new_caption),
            run_time=0.5,
        )

        self.play(
            water.animate.move_to(
                plant["roots"].get_center()
            ),
            run_time=1.5,
        )

        # Show simplified water transport.

        self.play(
            water.animate.move_to(
                plant["stem"].get_top()
            ),
            run_time=1.8,
        )

        self.play(
            FadeOut(water),
            Indicate(
                plant["leaves"],
                color=GREEN,
            ),
            run_time=0.8,
        )

        new_caption = Text(
            "Inputs reach the leaves",
            font_size=24,
            color=GREEN,
        )

        new_caption.move_to(caption)

        self.play(
            Transform(caption, new_caption),
            run_time=0.5,
        )

        self.wait(2)
