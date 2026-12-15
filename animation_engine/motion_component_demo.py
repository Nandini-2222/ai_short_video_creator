"""
Reusable Motion Component Demonstration.

Tests multiple movement patterns using
the same reusable animation component.
"""

import sys
import math
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from animation_engine.components.motion_component import (
    MotionComponent,
)

from stem_engine.simulation_engine.physics import (
    simulate_free_fall,
)


class MotionComponentDemo(Scene):

    def construct(self):

        title = Text(
            "Reusable Motion Engine",
            font_size=36,
        ).to_edge(UP)

        self.play(Write(title))

        # =====================================
        # TEST 1: FREE FALL
        # =====================================

        heading = Text(
            "1. Free Fall",
            font_size=28,
            color=BLUE,
        ).next_to(title, DOWN)

        self.play(Write(heading))

        simulation = simulate_free_fall(
            initial_height=10.0,
            initial_velocity=0.0,
            gravity=9.81,
            fps=30,
        )

        frames = simulation["frames"]

        free_fall_points = [
            [
                0,
                -2.2 + frame["height"] * 0.4,
            ]
            for frame in frames
        ]

        free_fall_times = [
            frame["time"]
            for frame in frames
        ]

        ground = Line(
            LEFT * 5,
            RIGHT * 5,
            color=GREEN,
        ).shift(DOWN * 2.45)

        self.play(Create(ground))

        free_fall = MotionComponent({
            "points": free_fall_points,
            "timestamps": free_fall_times,
            "duration": 4,
            "object_type": "circle",
            "object_size": 0.25,
            "color": "yellow",
            "show_path": True,
        })

        free_fall.render(self)

        self.wait(1)

        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not title
            ]
        )

        # =====================================
        # TEST 2: PROJECTILE MOTION
        # =====================================

        heading = Text(
            "2. Projectile Motion",
            font_size=28,
            color=BLUE,
        ).next_to(title, DOWN)

        self.play(Write(heading))

        velocity = 10.0
        angle = math.radians(45)
        gravity = 9.81

        flight_time = (
            2 * velocity * math.sin(angle)
            / gravity
        )

        projectile_points = []
        projectile_times = []

        for index in range(61):

            t = flight_time * index / 60

            x = velocity * math.cos(angle) * t

            y = (
                velocity * math.sin(angle) * t
                - 0.5 * gravity * t ** 2
            )

            projectile_points.append([
                -4.0 + x * 0.8,
                -2.0 + max(0, y) * 0.8,
            ])

            projectile_times.append(t)

        ground = Line(
            LEFT * 5,
            RIGHT * 5,
            color=GREEN,
        ).shift(DOWN * 2.25)

        self.play(Create(ground))

        projectile = MotionComponent({
            "points": projectile_points,
            "timestamps": projectile_times,
            "duration": 4,
            "object_type": "circle",
            "object_size": 0.25,
            "color": "orange",
            "show_path": True,
        })

        projectile.render(self)

        self.wait(1)

        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not title
            ]
        )

        # =====================================
        # TEST 3: CIRCULAR MOTION
        # =====================================

        heading = Text(
            "3. Circular Motion",
            font_size=28,
            color=BLUE,
        ).next_to(title, DOWN)

        self.play(Write(heading))

        circular_points = []

        radius = 1.8

        for index in range(121):

            angle = 2 * math.pi * index / 120

            x = radius * math.cos(angle)

            y = radius * math.sin(angle) - 0.4

            circular_points.append([x, y])

        center = Dot(
            DOWN * 0.4,
            radius=0.3,
            color=YELLOW,
        )

        self.play(FadeIn(center))

        circular = MotionComponent({
            "points": circular_points,
            "duration": 5,
            "object_type": "circle",
            "object_size": 0.2,
            "color": "green",
            "show_path": True,
        })

        circular.render(self)

        self.wait(1)

        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not title
            ]
        )

        # =====================================
        # FINAL SUMMARY
        # =====================================

        summary = VGroup(
            Text(
                "One Reusable Motion Component",
                font_size=30,
                color=GREEN,
            ),
            Text(
                "Three Different Movement Patterns",
                font_size=26,
            ),
            Text(
                "Free Fall | Projectile | Circular",
                font_size=24,
                color=BLUE,
            ),
            Text(
                "No Changes to Component Logic",
                font_size=24,
                color=YELLOW,
            ),
        ).arrange(DOWN, buff=0.5)

        self.play(Write(summary))

        self.wait(3)