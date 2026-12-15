"""
Calculation-driven Free Fall Animation.

Uses the Physics Simulation Engine to generate
scientifically calculated object movement.
"""

import sys
from pathlib import Path
from typing import Text

from manim import *

# Make the project modules accessible to Manim.

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stem_engine.simulation_engine.physics import (
    simulate_free_fall,
)


class FreeFallSimulation(Scene):

    def construct(self):

        # 1. Simulation input parameters

        initial_height = 10.0
        initial_velocity = 0.0
        gravity = 9.81

        # 2. Generate actual simulation data

        simulation = simulate_free_fall(
            initial_height=initial_height,
            initial_velocity=initial_velocity,
            gravity=gravity,
            fps=30,
        )

        frames = simulation["frames"]
        results = simulation["results"]

        impact_time = results["impact_time"]
        impact_speed = results["impact_speed"]

        # 3. Create animation title

        title = Text(
            "Free Fall Simulation",
            font_size=36,
        ).to_edge(UP)

        subtitle = Text(
            "Calculation-based motion",
            font_size=22,
            color=BLUE,
        ).next_to(title, DOWN)

        # 4. Create ground and height scale

        ground_y = -2.5
        visual_height = 4.0
        scale = visual_height / initial_height

        ground = Line(
            LEFT * 5,
            RIGHT * 5,
            color=GREEN,
        ).shift(DOWN * 2.5)

        ground_label = Text(
            "Ground",
            font_size=20,
            color=GREEN,
        ).next_to(ground, DOWN)

        ball_radius = 0.22
        ball_x = -2.5

        # 5. Track the simulation time

        time_tracker = ValueTracker(0)

        def get_height():
            t = time_tracker.get_value()

            # Interpolate between calculated samples.

            for first, second in zip(
                frames, frames[1:]
            ):
                if first["time"] <= t <= second["time"]:

                    interval = (
                        second["time"] - first["time"]
                    )

                    if interval == 0:
                        return second["height"]

                    ratio = (
                        t - first["time"]
                    ) / interval

                    return (
                        first["height"]
                        + ratio * (
                            second["height"]
                            - first["height"]
                        )
                    )

            return frames[-1]["height"]

        def get_velocity():
            return (
                initial_velocity
                - gravity * time_tracker.get_value()
            )

        # 6. Create the falling object

        ball = Circle(
            radius=ball_radius,
            color=YELLOW,
            fill_opacity=1,
        )

        def update_ball(mob):

            height = get_height()

            mob.move_to([
                ball_x,
                ground_y + ball_radius + height * scale,
                0,
            ])

        update_ball(ball)

        ball.add_updater(update_ball)

        # 7. Create gravity direction arrow

        gravity_arrow = Arrow(
            UP * 0.4,
            DOWN * 0.5,
            color=RED,
            buff=0,
        )

        gravity_arrow.next_to(ball, RIGHT)

        gravity_arrow.add_updater(
            lambda mob: mob.next_to(ball, RIGHT)
        )

        # 8. Create live simulation information

        time_label = Text(
            "Time (s):",
            font_size=24,
        ).move_to([1.2, 1.2, 0])

        time_value = DecimalNumber(
            0,
            num_decimal_places=2,
            font_size=26,
            color=YELLOW,
            mob_class=Text,
        ).move_to([3.5, 1.2, 0])

        time_value.add_updater(
            lambda mob: mob.set_value(
                time_tracker.get_value()
            )
        )

        height_label = Text(
            "Height (m):",
            font_size=24,
        ).move_to([1.2, 0.4, 0])

        height_value = DecimalNumber(
            initial_height,
            num_decimal_places=2,
            font_size=26,
            color=BLUE,
            mob_class=Text,
        ).move_to([3.5, 0.4, 0])

        height_value.add_updater(
            lambda mob: mob.set_value(get_height())
        )

        velocity_label = Text(
            "Velocity (m/s):",
            font_size=24,
        ).move_to([1.2, -0.4, 0])

        velocity_value = DecimalNumber(
            initial_velocity,
            num_decimal_places=2,
            font_size=26,
            color=ORANGE,
            mob_class=Text,
        ).move_to([3.5, -0.4, 0])

        velocity_value.add_updater(
            lambda mob: mob.set_value(
                get_velocity()
            )
        )

        gravity_label = Text(
            f"Gravity: {gravity} m/s²",
            font_size=23,
            color=RED,
        ).move_to([2.0, -1.2, 0])

        # 9. Display initial animation elements

        self.play(Write(title))
        self.play(FadeIn(subtitle))

        self.play(
            Create(ground),
            FadeIn(ground_label),
        )

        self.play(
            FadeIn(ball),
            FadeIn(gravity_arrow),
        )

        self.play(
            FadeIn(time_label),
            FadeIn(time_value),
            FadeIn(height_label),
            FadeIn(height_value),
            FadeIn(velocity_label),
            FadeIn(velocity_value),
            FadeIn(gravity_label),
        )

        self.wait(1)

        # 10. Animate using calculated simulation time

        self.play(
            time_tracker.animate.set_value(impact_time),
            run_time=impact_time * 3,
            rate_func=linear,
        )

        # Stop updating after impact.

        ball.clear_updaters()
        gravity_arrow.clear_updaters()
        time_value.clear_updaters()
        height_value.clear_updaters()
        velocity_value.clear_updaters()

        self.play(FadeOut(gravity_arrow))

        self.wait(1)

        # 11. Display calculated final results

        self.play(
            FadeOut(ball),
            FadeOut(ground),
            FadeOut(ground_label),
            FadeOut(time_label),
            FadeOut(time_value),
            FadeOut(height_label),
            FadeOut(height_value),
            FadeOut(velocity_label),
            FadeOut(velocity_value),
            FadeOut(gravity_label),
            FadeOut(subtitle),
        )

        result_title = Text(
            "Simulation Results",
            font_size=32,
            color=GREEN,
        )

        result_time = Text(
            f"Impact Time: {impact_time:.3f} seconds",
            font_size=28,
        )

        result_speed = Text(
            f"Impact Speed: {impact_speed:.3f} m/s",
            font_size=28,
        )

        conclusion = Text(
            "Gravity increases downward velocity.",
            font_size=24,
            color=BLUE,
        )

        result_group = VGroup(
            result_title,
            result_time,
            result_speed,
            conclusion,
        ).arrange(DOWN, buff=0.45)

        self.play(Write(result_title))
        self.play(Write(result_time))
        self.play(Write(result_speed))
        self.play(Write(conclusion))

        self.wait(3)