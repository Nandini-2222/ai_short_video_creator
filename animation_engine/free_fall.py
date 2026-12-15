
from manim import *

class FreeFallDemo(Scene):
    def construct(self):

        title = Text("Understanding Free Fall", font_size=34)
        title.to_edge(UP)

        # Ground
        ground = Line(
            LEFT * 5,
            RIGHT * 5,
            color=GREEN
        ).shift(DOWN * 2.5)

        # Ball at starting position
        ball = Circle(
            radius=0.3,
            color=YELLOW,
            fill_opacity=1
        ).move_to(UP * 2)

        # Gravity arrow
        gravity_arrow = Arrow(
            start=UP * 0.5,
            end=DOWN * 0.8,
            color=RED
        ).next_to(ball, RIGHT)

        gravity_label = Text(
            "Gravity",
            font_size=22,
            color=RED
        ).next_to(gravity_arrow, RIGHT)

        explanation = Text(
            "Gravity accelerates the object downward",
            font_size=23
        ).to_edge(DOWN)

        self.play(Write(title))
        self.play(Create(ground))
        self.play(FadeIn(ball))
        self.play(
            GrowArrow(gravity_arrow),
            FadeIn(gravity_label)
        )
        self.play(Write(explanation))

        # Actual falling motion
        self.play(
            ball.animate.move_to(
                DOWN * 2.15
            ),
            gravity_arrow.animate.shift(
                DOWN * 3.5
            ),
            gravity_label.animate.shift(
                DOWN * 3.5
            ),
            run_time=3,
            rate_func=rate_functions.ease_in_quad
        )

        self.wait(2)
