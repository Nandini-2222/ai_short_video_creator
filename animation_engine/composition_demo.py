
import json
import textwrap

from pathlib import Path

from manim import *

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)

from animation_engine.visual_objects.composition import (
    compose_visual_objects,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30
config.background_color = "#101827"


def make_text(
    content,
    font_size=28,
    color=WHITE,
    wrap_width=28,
):

    wrapped = textwrap.fill(
        str(content),
        width=wrap_width,
    )

    text = Text(
        wrapped,
        font_size=font_size,
        color=color,
    )

    if text.width > 3.8:

        text.scale_to_fit_width(3.8)

    return text


class AutomaticCompositionDemo(Scene):

    def construct(self):

        path = Path(
            "outputs/educational_scenes/"
            "photosynthesis_segment_voice_ready.json"
        )

        package = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

        topic = package["topic"]

        stages = package[
            "source_instruction"
        ]["config"]["stages"]

        title = make_text(
            topic,
            font_size=36,
            color=BLUE,
        )

        title.to_edge(
            UP,
            buff=0.35,
        )

        self.add(title)

        for index, stage in enumerate(
            stages,
            start=1,
        ):

            selection = select_visual_objects(
                topic=topic,
                stage_label=stage["label"],
                stage_description=stage[
                    "description"
                ],
            )

            composition = compose_visual_objects(
                selection,
                layout="auto",
            )

            print(
                "\n[COMPOSITION] Stage:",
                index,
                stage["label"],
            )

            print(
                "[COMPOSITION] Status:",
                composition["status"],
            )

            print(
                "[COMPOSITION] Layout:",
                composition["layout"],
            )

            print(
                "[COMPOSITION] Objects:",
                composition["object_count"],
            )

            if (
                composition["status"]
                != "composition_ready"
            ):

                continue

            print(
                "[COMPOSITION] Validation:",
                composition["validation"],
            )

            print(
                "[COMPOSITION] Positions:",
                composition["positions"],
            )

            stage_title = make_text(
                f"Stage {index}: {stage['label']}",
                font_size=26,
                color=YELLOW,
            )

            stage_title.next_to(
                title,
                DOWN,
                buff=0.3,
            )

            description = make_text(
                stage["description"],
                font_size=24,
            )

            if description.height > 0.8:

                description.scale_to_fit_height(
                    0.8
                )

            description.to_edge(
                DOWN,
                buff=0.45,
            )

            visuals = composition["group"]

            self.play(
                FadeIn(stage_title),
                FadeIn(description),
                FadeIn(visuals),
                run_time=0.6,
            )

            self.wait(3)

            self.play(
                FadeOut(stage_title),
                FadeOut(description),
                FadeOut(visuals),
                run_time=0.4,
            )

        self.wait(0.5)

        print(
            "\n[COMPOSITION] Demo completed."
        )
