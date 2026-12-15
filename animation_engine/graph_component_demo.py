"""
Reusable Graph Component Demonstration.

Demonstrates multiple educational graphs
using the same reusable GraphComponent.
"""

import sys
import math
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_engine.components.graph_component import (
    GraphComponent,
)

from stem_engine.simulation_engine.optimization import (
    simulate_gradient_descent,
)


class GraphComponentDemo(Scene):

    def construct(self):

        # =====================================
        # INTRODUCTION
        # =====================================

        intro = VGroup(

            Text(
                "Reusable Graph Engine",
                font_size=40,
                color=BLUE,
            ),

            Text(
                "One Engine - Multiple Subjects",
                font_size=28,
            ),

            Text(
                "Calculation-Based Visualization",
                font_size=24,
                color=GREEN,
            ),

        ).arrange(DOWN, buff=0.5)

        self.play(Write(intro))

        self.wait(2)

        self.play(FadeOut(intro))

        # =====================================
        # TEST 1: QUADRATIC FUNCTION
        # =====================================

        quadratic_points = []

        for index in range(101):

            x = -3 + index * 0.06

            y = x ** 2

            quadratic_points.append([x, y])

        quadratic = GraphComponent({

            "title": "Mathematics: Quadratic Function",

            "points": quadratic_points,

            "x_label": "X",

            "y_label": "f(x)",

            "x_range": [-3, 3, 1],

            "y_range": [0, 10, 2],

            "color": "blue",

            "duration": 4,

            "show_points": False,

            "animate_marker": True,

        })

        quadratic.render(self)

        formula = Text(
            "f(x) = x²",
            font_size=28,
            color=YELLOW,
        ).to_edge(DOWN)

        self.play(Write(formula))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # TEST 2: OHM'S LAW
        # =====================================

        resistance = 5.0

        ohms_points = []

        for index in range(21):

            current = index * 0.1

            voltage = current * resistance

            ohms_points.append([
                current,
                voltage,
            ])

        ohms_graph = GraphComponent({

            "title": "Electrical Engineering: Ohm's Law",

            "points": ohms_points,

            "x_label": "Current (A)",

            "y_label": "Voltage (V)",

            "x_range": [0, 2.5, 0.5],

            "y_range": [0, 12, 2],

            "color": "green",

            "duration": 4,

            "show_points": True,

            "animate_marker": True,

            "x_length": 8,

        })

        ohms_graph.render(self)

        formula = Text(
            "V = I × R | Resistance = 5 Ohms",
            font_size=25,
            color=YELLOW,
        ).to_edge(DOWN)

        self.play(Write(formula))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # TEST 3: SINE WAVE
        # =====================================

        sine_points = []

        for index in range(201):

            x = 4 * math.pi * index / 200

            y = math.sin(x)

            sine_points.append([x, y])

        sine_graph = GraphComponent({

            "title": "Electronics: Sine Wave",

            "points": sine_points,

            "x_label": "Angle (rad)",

            "y_label": "Amplitude",

            "x_range": [0, 13, 2],

            "y_range": [-1.5, 1.5, 0.5],

            "color": "purple",

            "duration": 5,

            "show_points": False,

            "animate_marker": True,

            "x_length": 8,

        })

        sine_graph.render(self)

        formula = Text(
            "y = sin(x)",
            font_size=28,
            color=YELLOW,
        ).to_edge(DOWN)

        self.play(Write(formula))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # TEST 4: GRADIENT DESCENT LOSS
        # =====================================

        simulation = simulate_gradient_descent(

            initial_x=2.5,

            learning_rate=0.2,

            max_iterations=30,

            tolerance=0.001,

        )

        steps = simulation["steps"]

        results = simulation["results"]

        loss_points = [

            [
                step["iteration"],
                step["loss"],
            ]

            for step in steps

        ]

        loss_graph = GraphComponent({

            "title": "Machine Learning: Loss Reduction",

            "points": loss_points,

            "x_label": "Iteration",

            "y_label": "Loss",

            "color": "orange",

            "duration": 5,

            "show_points": True,

            "animate_marker": True,

            "x_length": 8,

        })

        loss_graph.render(self)

        result_text = Text(

            f"Loss Reduction: "
            f"{results['loss_reduction_percent']:.6f}%",

            font_size=26,

            color=GREEN,

        ).to_edge(DOWN)

        self.play(Write(result_text))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # FINAL SUMMARY
        # =====================================

        summary = VGroup(

            Text(
                "One Reusable Graph Component",
                font_size=34,
                color=GREEN,
            ),

            Text(
                "Four Different Educational Concepts",
                font_size=28,
            ),

            Text(
                "Mathematics",
                font_size=25,
                color=BLUE,
            ),

            Text(
                "Electrical Engineering",
                font_size=25,
                color=GREEN,
            ),

            Text(
                "Electronics",
                font_size=25,
                color=PURPLE,
            ),

            Text(
                "Artificial Intelligence / ML",
                font_size=25,
                color=ORANGE,
            ),

            Text(
                "No Changes to Graph Rendering Logic",
                font_size=24,
                color=YELLOW,
            ),

        ).arrange(DOWN, buff=0.35)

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