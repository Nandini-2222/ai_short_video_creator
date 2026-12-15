"""
Calculation-driven Gradient Descent Animation.

Uses the Optimization Simulation Engine to generate
mathematically calculated object movement.
"""

import sys
from pathlib import Path

from manim import *

# Make project modules accessible to Manim.

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stem_engine.simulation_engine.optimization import (
    simulate_gradient_descent,
)


class GradientDescentSimulation(Scene):

    def construct(self):

        # 1. Simulation input parameters

        initial_x = 2.5
        learning_rate = 0.2
        max_iterations = 30
        tolerance = 0.001

        # 2. Generate actual optimization data

        simulation = simulate_gradient_descent(
            initial_x=initial_x,
            learning_rate=learning_rate,
            max_iterations=max_iterations,
            tolerance=tolerance,
        )

        steps = simulation["steps"]
        results = simulation["results"]

        # 3. Create title and subtitle

        title = Text(
            "Gradient Descent Simulation",
            font_size=36,
        ).to_edge(UP)

        subtitle = Text(
            "Calculation-based optimization",
            font_size=22,
            color=BLUE,
        ).next_to(title, DOWN)

        # 4. Create graph axes

        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[0, 10, 2],
            x_length=6.5,
            y_length=4.5,
            tips=False,
            axis_config={
                "include_numbers": False,
            },
        ).shift(LEFT * 2.8 + DOWN * 0.4)

        graph = axes.plot(
            lambda x: x ** 2,
            color=BLUE,
        )

        graph_label = Text(
            "f(x) = x²",
            font_size=24,
            color=BLUE,
        ).next_to(axes, DOWN)

        x_label = Text(
            "x",
            font_size=20,
        ).next_to(
            axes.x_axis,
            RIGHT,
            buff=0.1,
        )

        y_label = Text(
            "Loss",
            font_size=20,
        ).next_to(
            axes.y_axis,
            UP,
            buff=0.1,
        )

        # 5. Create starting point and minimum

        first_step = steps[0]

        dot = Dot(
            axes.c2p(
                first_step["x"],
                first_step["loss"],
            ),
            radius=0.10,
            color=YELLOW,
        )

        minimum = Dot(
            axes.c2p(0, 0),
            radius=0.12,
            color=GREEN,
        )

        minimum_label = Text(
            "Minimum",
            font_size=18,
            color=GREEN,
        ).next_to(minimum, DOWN, buff=0.1)

        # 6. Create information panel

        panel = RoundedRectangle(
            width=5.0,
            height=4.8,
            corner_radius=0.2,
            stroke_color=GREY,
            stroke_width=1.5,
        ).move_to([3.3, -0.2, 0])

        panel_title = Text(
            "Optimization Details",
            font_size=25,
            color=BLUE,
        ).move_to([3.3, 1.8, 0])

        iteration_label = Text(
            "Iteration:",
            font_size=22,
        ).move_to([2.0, 1.0, 0])

        position_label = Text(
            "Position (x):",
            font_size=22,
        ).move_to([2.0, 0.3, 0])

        loss_label = Text(
            "Loss:",
            font_size=22,
        ).move_to([2.0, -0.4, 0])

        gradient_label = Text(
            "Gradient:",
            font_size=22,
        ).move_to([2.0, -1.1, 0])

        learning_rate_label = Text(
            f"Learning Rate: {learning_rate}",
            font_size=22,
            color=ORANGE,
        ).move_to([3.3, -1.9, 0])

        # 7. Create numerical displays
        # mob_class=Text avoids LaTeX dependency.

        iteration_value = DecimalNumber(
            0,
            num_decimal_places=0,
            font_size=25,
            color=YELLOW,
            mob_class=Text,
        ).move_to([4.5, 1.0, 0])

        position_value = DecimalNumber(
            first_step["x"],
            num_decimal_places=5,
            font_size=25,
            color=YELLOW,
            mob_class=Text,
        ).move_to([4.5, 0.3, 0])

        loss_value = DecimalNumber(
            first_step["loss"],
            num_decimal_places=6,
            font_size=25,
            color=GREEN,
            mob_class=Text,
        ).move_to([4.5, -0.4, 0])

        gradient_value = DecimalNumber(
            first_step["gradient"],
            num_decimal_places=5,
            font_size=25,
            color=ORANGE,
            mob_class=Text,
        ).move_to([4.5, -1.1, 0])

        # 8. Display initial elements

        self.play(Write(title))
        self.play(FadeIn(subtitle))

        self.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
        )

        self.play(
            Create(graph),
            FadeIn(graph_label),
        )

        self.play(
            FadeIn(minimum),
            FadeIn(minimum_label),
            FadeIn(dot),
        )

        self.play(
            Create(panel),
            FadeIn(panel_title),
            FadeIn(iteration_label),
            FadeIn(position_label),
            FadeIn(loss_label),
            FadeIn(gradient_label),
            FadeIn(learning_rate_label),
            FadeIn(iteration_value),
            FadeIn(position_value),
            FadeIn(loss_value),
            FadeIn(gradient_value),
        )

        self.wait(1)

        # 9. Animate actual optimization steps

        for step in steps[1:]:

            target_x = step["x"]

            current_x = axes.p2c(
                dot.get_center()
            )[0]

            # Move along the objective function curve.

            path = ParametricFunction(
                lambda t: axes.c2p(
                    current_x
                    + (target_x - current_x) * t,

                    (
                        current_x
                        + (target_x - current_x) * t
                    ) ** 2,
                ),
                t_range=[0, 1],
            )

            self.play(
                MoveAlongPath(dot, path),

                iteration_value.animate.set_value(
                    step["iteration"]
                ),

                position_value.animate.set_value(
                    step["x"]
                ),

                loss_value.animate.set_value(
                    step["loss"]
                ),

                gradient_value.animate.set_value(
                    step["gradient"]
                ),

                run_time=0.65,
                rate_func=linear,
            )

        # 10. Display convergence status

        status_text = (
            "Convergence Achieved!"
            if results["converged"]
            else "Maximum Iterations Reached"
        )

        status = Text(
            status_text,
            font_size=28,
            color=(
                GREEN
                if results["converged"]
                else ORANGE
            ),
        ).to_edge(DOWN)

        self.play(Write(status))

        self.wait(2)

        # 11. Remove graph and information panel

        self.play(
            *[
                FadeOut(mob)
                for mob in list(self.mobjects)
                if mob is not title
            ]
        )

        # 12. Display final calculated results

        result_title = Text(
            "Optimization Results",
            font_size=32,
            color=GREEN,
        )

        initial_loss_text = Text(
            f"Initial Loss: {results['initial_loss']}",
            font_size=26,
        )

        final_loss_text = Text(
            f"Final Loss: {results['final_loss']:.8f}",
            font_size=26,
        )

        final_x_text = Text(
            f"Final Position: {results['final_x']:.8f}",
            font_size=26,
        )

        iterations_text = Text(
            f"Iterations: {results['iterations']}",
            font_size=26,
        )

        reduction_text = Text(
            "Loss Reduction: "
            f"{results['loss_reduction_percent']:.6f}%",
            font_size=26,
            color=GREEN,
        )

        result_group = VGroup(
            result_title,
            initial_loss_text,
            final_loss_text,
            final_x_text,
            iterations_text,
            reduction_text,
        ).arrange(DOWN, buff=0.35)

        for item in result_group:
            self.play(Write(item))

        self.wait(3)