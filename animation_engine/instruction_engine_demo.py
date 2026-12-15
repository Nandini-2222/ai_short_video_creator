"""
Instruction-Driven Educational Animation Demo.

Demonstrates automatic component selection and
execution across multiple educational subjects.
"""

import sys
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_engine.instructions.instruction_schema import (
    create_instruction,
)

from animation_engine.instructions.instruction_executor import (
    InstructionExecutor,
)

from stem_engine.simulation_engine.physics import (
    simulate_free_fall,
)

from stem_engine.simulation_engine.optimization import (
    simulate_gradient_descent,
)


class InstructionEngineDemo(Scene):

    def construct(self):

        executor = InstructionExecutor()

        # =====================================
        # 1. INTRODUCTION
        # =====================================

        intro = VGroup(
            Text(
                "Instruction-Driven Animation Engine",
                font_size=32,
                color=BLUE,
            ),
            Text(
                "Automatic Component Selection",
                font_size=28,
            ),
            Text(
                "Multiple Educational Subjects",
                font_size=24,
                color=GREEN,
            ),
        ).arrange(DOWN, buff=0.5)

        self.play(Write(intro))
        self.wait(2)
        self.play(FadeOut(intro))

        # =====================================
        # 2. PHYSICS: FREE FALL
        # =====================================

        simulation = simulate_free_fall(
            initial_height=10.0,
            initial_velocity=0.0,
            gravity=9.81,
            fps=30,
        )

        frames = simulation["frames"]

        motion_points = [
            [0, -2.2 + frame["height"] * 0.4]
            for frame in frames
        ]

        timestamps = [
            frame["time"]
            for frame in frames
        ]

        free_fall_instruction = create_instruction(

            component_type="motion",

            instruction_id="scene_001",

            description="Free Fall under Gravity",

            config={
                "points": motion_points,
                "timestamps": timestamps,
                "object_type": "circle",
                "object_size": 0.25,
                "color": "yellow",
                "duration": 4,
                "show_path": True,
            },

            metadata={
                "subject": "Physics",
                "topic": "Free Fall",
            },
        )

        heading = Text(
            "Physics: Free Fall",
            font_size=32,
        ).to_edge(UP)

        ground = Line(
            LEFT * 5,
            RIGHT * 5,
            color=GREEN,
        ).shift(DOWN * 2.45)

        self.play(Write(heading), Create(ground))

        result = executor.execute(
            self,
            free_fall_instruction.to_json(),
        )

        print(
            "Scene 1 selected:",
            result["selected_component"],
        )

        self.wait(1)
        self.clear_scene()

        # =====================================
        # 3. MATHEMATICS: QUADRATIC FUNCTION
        # =====================================

        quadratic_points = []

        for index in range(101):

            x = -3 + 6 * index / 100

            quadratic_points.append([
                x,
                x ** 2,
            ])

        graph_instruction = create_instruction(

            component_type="graph",

            instruction_id="scene_002",

            description="Quadratic Function",

            config={
                "title": "Mathematics: Quadratic Function",
                "points": quadratic_points,
                "x_label": "X",
                "y_label": "f(x)",
                "x_range": [-3, 3, 1],
                "y_range": [0, 10, 2],
                "color": "blue",
                "duration": 4,
            },

            metadata={
                "subject": "Mathematics",
                "topic": "Quadratic Function",
            },
        )

        result = executor.execute(
            self,
            graph_instruction.to_json(),
        )

        print(
            "Scene 2 selected:",
            result["selected_component"],
        )

        self.wait(1)
        self.clear_scene()

        # =====================================
        # 4. COMPUTER SCIENCE: DATA TRANSFER
        # =====================================

        packet_instruction = create_instruction(

            component_type="motion",

            instruction_id="scene_003",

            description="Data Packet Transmission",

            config={
                "points": [
                    [-4, 0],
                    [-2, 0],
                    [0, 0],
                    [2, 0],
                    [4, 0],
                ],
                "object_type": "square",
                "object_size": 0.2,
                "color": "orange",
                "duration": 4,
                "show_path": True,
            },

            metadata={
                "subject": "Computer Science",
                "topic": "Data Communication",
            },
        )

        heading = Text(
            "Computer Science: Data Transfer",
            font_size=32,
        ).to_edge(UP)

        sender = RoundedRectangle(
            width=1.5,
            height=1.2,
            corner_radius=0.15,
            color=BLUE,
        ).move_to(LEFT * 4.8)

        receiver = RoundedRectangle(
            width=1.5,
            height=1.2,
            corner_radius=0.15,
            color=GREEN,
        ).move_to(RIGHT * 4.8)

        sender_label = Text(
            "Sender",
            font_size=22,
        ).next_to(sender, DOWN)

        receiver_label = Text(
            "Receiver",
            font_size=22,
        ).next_to(receiver, DOWN)

        self.play(
            Write(heading),
            Create(sender),
            Create(receiver),
            FadeIn(sender_label),
            FadeIn(receiver_label),
        )

        result = executor.execute(
            self,
            packet_instruction.to_json(),
        )

        print(
            "Scene 3 selected:",
            result["selected_component"],
        )

        self.wait(1)
        self.clear_scene()

        # =====================================
        # 5. AI/ML: GRADIENT DESCENT
        # =====================================

        simulation = simulate_gradient_descent(
            initial_x=2.5,
            learning_rate=0.2,
            max_iterations=30,
            tolerance=0.001,
        )

        loss_points = [
            [
                step["iteration"],
                step["loss"],
            ]
            for step in simulation["steps"]
        ]

        loss_instruction = create_instruction(

            component_type="graph",

            instruction_id="scene_004",

            description="Gradient Descent Loss Reduction",

            config={
                "title": "Machine Learning: Loss Reduction",
                "points": loss_points,
                "x_label": "Iteration",
                "y_label": "Loss",
                "color": "green",
                "duration": 5,
                "show_points": True,
                "x_length": 8,
            },

            metadata={
                "subject": "Artificial Intelligence",
                "topic": "Gradient Descent",
            },
        )

        result = executor.execute(
            self,
            loss_instruction.to_json(),
        )

        print(
            "Scene 4 selected:",
            result["selected_component"],
        )

        self.wait(1)
        self.clear_scene()

        # =====================================
        # 6. FINAL SUMMARY
        # =====================================

        summary = VGroup(

            Text(
                "Instruction Engine Successful",
                font_size=34,
                color=GREEN,
            ),

            Text(
                "4 Educational Applications",
                font_size=28,
            ),

            Text(
                "2 Reusable Animation Components",
                font_size=26,
                color=BLUE,
            ),

            Text(
                "Automatic Component Selection",
                font_size=25,
            ),

            Text(
                "Validated JSON Instructions",
                font_size=25,
                color=YELLOW,
            ),

            Text(
                "No Direct Component Imports",
                font_size=24,
            ),

        ).arrange(DOWN, buff=0.4)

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