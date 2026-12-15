"""
Reusable Process Engine Demonstration.

Demonstrates process animations across
multiple educational subjects using
a single reusable animation component.
"""

import sys
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_engine.components.process_component import (
    ProcessComponent,
)


class ProcessComponentDemo(Scene):

    def construct(self):

        # =====================================
        # 1. INTRODUCTION
        # =====================================

        intro = VGroup(

            Text(
                "Reusable Process Engine",
                font_size=38,
                color=BLUE,
            ),

            Text(
                "Multiple Educational Subjects",
                font_size=28,
                color=GREEN,
            ),

            Text(
                "One Reusable Animation Component",
                font_size=24,
            ),

        ).arrange(DOWN, buff=0.5)

        self.play(Write(intro))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # 2. BIOLOGY: PHOTOSYNTHESIS
        # =====================================

        photosynthesis = ProcessComponent({

            "title": "Biology: Photosynthesis",

            "layout": "horizontal",

            "duration": 6,

            "animate_flow": True,

            "show_descriptions": True,

            "stages": [

                {
                    "label": "Inputs",

                    "description":
                        "Plants use sunlight, water "
                        "and carbon dioxide.",

                    "color": "blue",
                },

                {
                    "label": "Photosynthesis",

                    "description":
                        "Chlorophyll captures light "
                        "energy to help produce sugars.",

                    "color": "green",
                },

                {
                    "label": "Outputs",

                    "description":
                        "Sugars store chemical energy "
                        "and oxygen is released.",

                    "color": "yellow",
                },

            ],

        })

        photosynthesis.render(self)

        print("Biology process rendered successfully")

        self.wait(1)

        self.clear_scene()

        # =====================================
        # 3. GEOGRAPHY: WATER CYCLE
        # =====================================

        water_cycle = ProcessComponent({

            "title": "Geography: Water Cycle",

            "layout": "horizontal",

            "duration": 6,

            "animate_flow": True,

            "show_descriptions": True,

            "stages": [

                {
                    "label": "Evaporation",

                    "description":
                        "Solar energy causes liquid "
                        "water to become water vapor.",

                    "color": "orange",
                },

                {
                    "label": "Condensation",

                    "description":
                        "Water vapor cools and forms "
                        "tiny water droplets.",

                    "color": "blue",
                },

                {
                    "label": "Precipitation",

                    "description":
                        "Water falls as rain, snow "
                        "or other precipitation.",

                    "color": "purple",
                },

                {
                    "label": "Collection",

                    "description":
                        "Water collects in rivers, "
                        "lakes, oceans and the ground.",

                    "color": "green",
                },

            ],

        })

        water_cycle.render(self)

        print("Geography process rendered successfully")

        self.wait(1)

        self.clear_scene()

        # =====================================
        # 4. COMPUTER SCIENCE: COMPILER
        # =====================================

        compiler = ProcessComponent({

            "title": "Computer Science: Compiler",

            "layout": "vertical",

            "duration": 7,

            "animate_flow": True,

            "show_descriptions": True,

            "stages": [

                {
                    "label": "Source Code",

                    "description":
                        "The programmer writes "
                        "instructions in a language.",

                    "color": "blue",
                },

                {
                    "label": "Lexical Analysis",

                    "description":
                        "Source code is divided "
                        "into meaningful tokens.",

                    "color": "green",
                },

                {
                    "label": "Syntax Analysis",

                    "description":
                        "The parser checks the "
                        "grammatical structure.",

                    "color": "yellow",
                },

                {
                    "label": "Semantic Analysis",

                    "description":
                        "The compiler checks meaning, "
                        "types and language rules.",

                    "color": "purple",
                },

                {
                    "label": "Code Generation",

                    "description":
                        "The compiler produces "
                        "target code.",

                    "color": "orange",
                },

            ],

        })

        compiler.render(self)

        print(
            "Computer Science process "
            "rendered successfully"
        )

        self.wait(1)

        self.clear_scene()

        # =====================================
        # 5. AI/ML: MODEL TRAINING
        # =====================================

        machine_learning = ProcessComponent({

            "title": "Machine Learning: Model Training",

            "layout": "horizontal",

            "duration": 6,

            "animate_flow": True,

            "show_descriptions": True,

            "stages": [

                {
                    "label": "Data Collection",

                    "description":
                        "Collect relevant data "
                        "for the learning problem.",

                    "color": "blue",
                },

                {
                    "label": "Preprocessing",

                    "description":
                        "Split and prepare data, "
                        "avoiding data leakage.",

                    "color": "orange",
                },

                {
                    "label": "Model Training",

                    "description":
                        "The algorithm learns "
                        "patterns from training data.",

                    "color": "purple",
                },

                {
                    "label": "Evaluation",

                    "description":
                        "Measure model performance "
                        "using held-out data.",

                    "color": "green",
                },

            ],

        })

        machine_learning.render(self)

        print("AI/ML process rendered successfully")

        self.wait(1)

        self.clear_scene()

        # =====================================
        # 6. FINAL SUMMARY
        # =====================================

        summary = VGroup(

            Text(
                "Reusable Process Engine Successful",
                font_size=32,
                color=GREEN,
            ),

            Text(
                "4 Educational Domains",
                font_size=28,
            ),

            Text(
                "Biology | Geography",
                font_size=25,
                color=BLUE,
            ),

            Text(
                "Computer Science | AI/ML",
                font_size=25,
                color=BLUE,
            ),

            Text(
                "Horizontal and Vertical Layouts",
                font_size=24,
            ),

            Text(
                "One Reusable Process Component",
                font_size=24,
                color=YELLOW,
            ),

        ).arrange(DOWN, buff=0.4)

        if summary.width > config.frame_width - 1:

            summary.scale_to_fit_width(
                config.frame_width - 1
            )

        self.play(Write(summary))

        self.wait(3)

    # =========================================
    # REUSABLE SCENE CLEANUP
    # =========================================

    def clear_scene(self):

        objects = list(self.mobjects)

        if objects:

            self.play(

                *[
                    FadeOut(obj)
                    for obj in objects
                ],

                run_time=0.7,

            )