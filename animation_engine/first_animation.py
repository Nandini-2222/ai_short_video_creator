
from manim import *

class GradientDescentDemo(Scene):
    def construct(self):

        title = Text(
            "Understanding Gradient Descent",
            font_size=34
        ).to_edge(UP)

        # Axes without numerical labels (avoids LaTeX for tick labels)
        axes = Axes(
            x_range=[-3, 3, 1],
            y_range=[0, 10, 2],
            x_length=9,
            y_length=5,
            tips=False,
            axis_config={
                "include_numbers": False,
            },
        )

        graph = axes.plot(
            lambda x: x**2,
            color=BLUE,
        )

        graph_label = Text(
            "f(x) = x squared",
            font_size=24,
            color=BLUE
        ).next_to(axes, RIGHT)

        # Starting point
        dot = Dot(
            axes.c2p(2.5, 2.5**2),
            color=YELLOW
        )

        # Minimum point
        minimum = Dot(
            axes.c2p(0, 0),
            color=GREEN
        )

        explanation = Text(
            "Moving towards the minimum",
            font_size=22
        ).to_edge(DOWN)

        self.play(Write(title))
        self.play(Create(axes))
        self.play(Create(graph))
        self.play(FadeIn(graph_label))
        self.play(FadeIn(dot), FadeIn(minimum))
        self.play(Write(explanation))

        # Move the point along the curve
        for x in [1.5, 0.8, 0.2, 0]:
            self.play(
                dot.animate.move_to(
                    axes.c2p(x, x**2)
                ),
                run_time=1.5
            )

        self.wait(2)
