
"""
Reusable Network Component Demonstration.

Demonstrates three educational applications
using a single reusable animation component.
"""

import sys
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_engine.components.network_component import (
    NetworkComponent,
)


class NetworkComponentDemo(Scene):

    def construct(self):

        # =====================================
        # 1. Introduction
        # =====================================

        intro = VGroup(

            Text(
                "Reusable Network Engine",
                font_size=40,
                color=BLUE,
            ),

            Text(
                "Multiple Educational Applications",
                font_size=28,
                color=WHITE,
            ),

            Text(
                "One Reusable Animation Component",
                font_size=24,
                color=GREEN,
            ),

        ).arrange(
            DOWN,
            buff=0.5,
        )

        self.play(Write(intro))

        self.wait(2)

        self.clear_scene()

        # =====================================
        # 2. Neural Network
        # =====================================

        self.show_neural_network()

        self.clear_scene()

        # =====================================
        # 3. Decision Tree
        # =====================================

        self.show_decision_tree()

        self.clear_scene()

        # =====================================
        # 4. Computer Network
        # =====================================

        self.show_computer_network()

        self.clear_scene()

        # =====================================
        # 5. Final summary
        # =====================================

        summary = VGroup(

            Text(
                "Reusable Network Engine Successful",
                font_size=34,
                color=GREEN,
            ),

            Text(
                "Artificial Neural Network",
                font_size=26,
                color=WHITE,
            ),

            Text(
                "Decision Tree",
                font_size=26,
                color=WHITE,
            ),

            Text(
                "Computer Network",
                font_size=26,
                color=WHITE,
            ),

            Text(
                "Horizontal, Vertical and Custom Layouts",
                font_size=24,
                color=YELLOW,
            ),

            Text(
                "One Reusable Network Component",
                font_size=24,
                color=BLUE,
            ),

        ).arrange(
            DOWN,
            buff=0.35,
        )

        if summary.width > config.frame_width - 1:

            summary.scale_to_fit_width(
                config.frame_width - 1
            )

        self.play(Write(summary))

        self.wait(3)

        print("\n" + "=" * 50)
        print("NETWORK COMPONENT DEMO SUCCESSFUL")
        print("=" * 50)

    # =========================================
    # Neural Network demonstration
    # =========================================

    def show_neural_network(self):

        print("\nRendering Neural Network...")

        nodes = []

        connections = []

        # Input layer

        for index in range(2):

            nodes.append({

                "id": f"i{index + 1}",

                "label": f"I{index + 1}",

                "layer": 0,

                "color": "blue",

                "shape": "circle",

            })

        # Hidden layer

        for index in range(3):

            nodes.append({

                "id": f"h{index + 1}",

                "label": f"H{index + 1}",

                "layer": 1,

                "color": "purple",

                "shape": "circle",

            })

        # Output layer

        nodes.append({

            "id": "o1",

            "label": "O1",

            "layer": 2,

            "color": "green",

            "shape": "circle",

        })

        # Input to hidden connections

        for input_index in range(2):

            for hidden_index in range(3):

                connections.append({

                    "source": f"i{input_index + 1}",

                    "target": f"h{hidden_index + 1}",

                    "color": "white",

                })

        # Hidden to output connections

        for hidden_index in range(3):

            connections.append({

                "source": f"h{hidden_index + 1}",

                "target": "o1",

                "color": "white",

            })

        network = NetworkComponent({

            "title": "Artificial Neural Network",

            "layout": "horizontal",

            "directed": True,

            "animate_flow": True,

            "show_labels": False,

            "duration": 7,

            "nodes": nodes,

            "connections": connections,

        })

        network.render(self)

        description = Text(

            "Signals travel from input to hidden to output layers.",

            font_size=23,

            color=YELLOW,

        ).to_edge(DOWN)

        if description.width > config.frame_width - 1:

            description.scale_to_fit_width(
                config.frame_width - 1
            )

        self.play(FadeIn(description))

        self.wait(2)

        print("Neural Network rendered successfully.")

    # =========================================
    # Decision Tree demonstration
    # =========================================

    def show_decision_tree(self):

        print("\nRendering Decision Tree...")

        network = NetworkComponent({

            "title": "Decision Tree Classification",

            "layout": "vertical",

            "directed": True,

            "animate_flow": True,

            "show_labels": True,

            "duration": 5,

            "nodes": [

                {
                    "id": "root",
                    "label": "Marks >= 40?",
                    "layer": 0,
                    "color": "blue",
                    "shape": "rectangle",
                },

                {
                    "id": "attendance",
                    "label": "Attendance >= 75%?",
                    "layer": 1,
                    "color": "purple",
                    "shape": "rectangle",
                },

                {
                    "id": "fail",
                    "label": "Fail",
                    "layer": 1,
                    "color": "red",
                    "shape": "rectangle",
                },

                {
                    "id": "pass",
                    "label": "Pass",
                    "layer": 2,
                    "color": "green",
                    "shape": "rectangle",
                },

                {
                    "id": "review",
                    "label": "Review",
                    "layer": 2,
                    "color": "orange",
                    "shape": "rectangle",
                },

            ],

            "connections": [

                {
                    "source": "root",
                    "target": "attendance",
                    "label": "Yes",
                },

                {
                    "source": "root",
                    "target": "fail",
                    "label": "No",
                },

                {
                    "source": "attendance",
                    "target": "pass",
                    "label": "Yes",
                },

                {
                    "source": "attendance",
                    "target": "review",
                    "label": "No",
                },

            ],

            "signal_path": [

                "root",
                "attendance",
                "pass",

            ],

        })

        network.render(self)

        description = Text(

            "Example: Marks = 80, Attendance = 90%",

            font_size=23,

            color=YELLOW,

        ).to_edge(DOWN)

        self.play(FadeIn(description))

        self.wait(2)

        print("Decision Tree rendered successfully.")

    # =========================================
    # Computer Network demonstration
    # =========================================

    def show_computer_network(self):

        print("\nRendering Computer Network...")

        network = NetworkComponent({

            "title": "Computer Network: Data Transmission",

            "layout": "custom",

            "directed": False,

            "animate_flow": True,

            "show_labels": False,

            "duration": 5,

            "nodes": [

                {
                    "id": "client_a",
                    "label": "Client A",
                    "position": [-4, 1.5],
                    "color": "blue",
                    "shape": "rectangle",
                },

                {
                    "id": "client_b",
                    "label": "Client B",
                    "position": [-4, -1.5],
                    "color": "blue",
                    "shape": "rectangle",
                },

                {
                    "id": "router",
                    "label": "Router",
                    "position": [0, 0],
                    "color": "purple",
                    "shape": "rectangle",
                },

                {
                    "id": "server",
                    "label": "Server",
                    "position": [4, 1.5],
                    "color": "green",
                    "shape": "rectangle",
                },

                {
                    "id": "client_c",
                    "label": "Client C",
                    "position": [4, -1.5],
                    "color": "blue",
                    "shape": "rectangle",
                },

            ],

            "connections": [

                {
                    "source": "client_a",
                    "target": "router",
                },

                {
                    "source": "client_b",
                    "target": "router",
                },

                {
                    "source": "router",
                    "target": "server",
                },

                {
                    "source": "router",
                    "target": "client_c",
                },

            ],

            "signal_path": [

                "client_a",
                "router",
                "server",
                "router",
                "client_a",

            ],

        })

        network.render(self)

        description = Text(

            "A request travels to the server and a response returns.",

            font_size=23,

            color=YELLOW,

        ).to_edge(DOWN)

        if description.width > config.frame_width - 1:

            description.scale_to_fit_width(
                config.frame_width - 1
            )

        self.play(FadeIn(description))

        self.wait(2)

        print("Computer Network rendered successfully.")

    # =========================================
    # Clear previous scene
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
