
"""
Generalized Educational Animation Scene.

Reads a validated JSON instruction and renders
the appropriate reusable animation component.

No AI requests are made during rendering.
"""

import os
import sys

from pathlib import Path

from manim import *


PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent
)

if str(PROJECT_ROOT) not in sys.path:

    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from stem_engine.instruction_exporter import (
    load_animation_instruction,
)

from animation_engine.instructions.instruction_executor import (
    InstructionExecutor,
)


class GeneralizedTopicScene(Scene):

    def fit_text(
        self,
        text,
        font_size=30,
        color=WHITE,
        max_width=None,
    ):

        mob = Text(
            str(text),
            font_size=font_size,
            color=color,
        )

        if max_width is None:

            max_width = (
                config.frame_width - 1
            )

        if mob.width > max_width:

            mob.scale_to_fit_width(
                max_width
            )

        return mob


    def clear_scene(self):

        if self.mobjects:

            self.play(
                *[
                    FadeOut(mob)
                    for mob in list(
                        self.mobjects
                    )
                ],
                run_time=0.6,
            )


    def construct(self):

        instruction_path = os.environ.get(
            "EDUCATIONAL_INSTRUCTION_FILE",
            "",
        ).strip()

        if not instruction_path:

            raise ValueError(
                "EDUCATIONAL_INSTRUCTION_FILE "
                "environment variable is missing."
            )

        package = load_animation_instruction(
            instruction_path
        )

        instruction = package[
            "instruction"
        ]

        metadata = instruction.get(
            "metadata",
            {},
        )

        topic = package.get(
            "topic",
            "Educational Animation",
        )

        subject = metadata.get(
            "subject",
            "Education",
        )

        component_type = instruction[
            "component_type"
        ]

        executor = InstructionExecutor()

        # ==========================================
        # INTRODUCTION
        # ==========================================

        title = self.fit_text(
            topic,
            font_size=42,
            color=BLUE,
        )

        subject_text = self.fit_text(
            subject,
            font_size=28,
            color=YELLOW,
        )

        subtitle = self.fit_text(
            "Dynamic Educational Visualization",
            font_size=24,
            color=WHITE,
        )

        intro = VGroup(
            title,
            subject_text,
            subtitle,
        ).arrange(
            DOWN,
            buff=0.5,
        )

        if intro.height > config.frame_height - 1:

            intro.scale_to_fit_height(
                config.frame_height - 1
            )

        self.play(
            FadeIn(title),
            run_time=0.8,
        )

        self.play(
            FadeIn(subject_text),
            FadeIn(subtitle),
            run_time=0.8,
        )

        self.wait(1.5)

        self.clear_scene()

        # ==========================================
        # MAIN ANIMATION
        # ==========================================

        if component_type == "motion":

            heading = self.fit_text(
                topic,
                font_size=34,
                color=BLUE,
            ).to_edge(UP)

            self.play(
                FadeIn(heading)
            )

        execution_result = executor.execute(
            self,
            instruction,
        )

        if execution_result["status"] != "success":

            raise RuntimeError(
                "Animation execution failed."
            )

        self.wait(1.5)

        self.clear_scene()


        # ==========================================
        # SUMMARY - READABLE LEARNING POINTS
        # ==========================================

        import textwrap

        frame_width = config.frame_width
        frame_height = config.frame_height

        portrait = frame_height > frame_width

        takeaways = metadata.get(
            "learning_takeaways",
            [],
        )[:4]

        # ==========================================
        # 1. Summary title
        # ==========================================

        summary_title = self.fit_text(
            "Key Learning Points",
            font_size=42,
            color=GREEN,
            max_width=frame_width * 0.90,
        )

        summary_title.to_edge(
            UP,
            buff=frame_height * 0.05,
        )

        self.play(
            FadeIn(summary_title),
            run_time=0.7,
        )

        # ==========================================
        # 2. Progress indicator
        # ==========================================

        total_points = len(takeaways)

        if total_points > 0:

            progress_width = frame_width * 0.85

            segment_width = (
                progress_width / total_points
            ) * 0.85

            progress_bars = VGroup()

            for index in range(total_points):

                segment = Rectangle(
                    width=segment_width,
                    height=0.10,
                    stroke_width=0,
                    fill_color=GREY,
                    fill_opacity=0.5,
                )

                progress_bars.add(segment)

            progress_bars.arrange(
                RIGHT,
                buff=(
                    progress_width / total_points
                ) * 0.15,
            )

            progress_bars.to_edge(
                DOWN,
                buff=frame_height * 0.07,
            )

            self.play(
                FadeIn(progress_bars),
                run_time=0.4,
            )

            # ======================================
            # 3. Display learning points individually
            # ======================================

            for index, takeaway in enumerate(
                takeaways,
                start=1,
            ):

                point_number = self.fit_text(
                    f"Point {index} of {total_points}",
                    font_size=28,
                    color=YELLOW,
                    max_width=frame_width * 0.85,
                )

                point_number.move_to([
                    0,
                    frame_height * 0.25,
                    0,
                ])

                # Wrap long sentences

                wrapped_text = textwrap.fill(
                    str(takeaway),
                    width=26 if portrait else 52,
                    break_long_words=True,
                    break_on_hyphens=False,
                )

                learning_text = Text(
                    wrapped_text,
                    font_size=38,
                    color=WHITE,
                    line_spacing=0.8,
                )

                # Responsive learning card

                card_width = frame_width * 0.88

                card_height = frame_height * 0.40

                card = RoundedRectangle(
                    width=card_width,
                    height=card_height,
                    corner_radius=0.20,
                    stroke_color=GREEN,
                    stroke_width=2.5,
                    fill_color=GREEN,
                    fill_opacity=0.10,
                )

                # Fit text within card boundaries

                if learning_text.width > card_width * 0.85:

                    learning_text.scale_to_fit_width(
                        card_width * 0.85
                    )

                if learning_text.height > card_height * 0.75:

                    learning_text.scale_to_fit_height(
                        card_height * 0.75
                    )

                card.move_to([
                    0,
                    -frame_height * 0.04,
                    0,
                ])

                learning_text.move_to(
                    card.get_center()
                )

                learning_card = VGroup(
                    card,
                    learning_text,
                )

                # ==================================
                # 4. Animate learning card
                # ==================================

                self.play(
                    FadeIn(point_number),
                    FadeIn(learning_card),
                    run_time=0.6,
                )

                self.play(
                    progress_bars[index - 1]
                    .animate.set_fill(
                        GREEN,
                        opacity=1,
                    ),
                    run_time=0.3,
                )

                # ==================================
                # 5. Automatic reading time
                # ==================================

                word_count = len(
                    str(takeaway).split()
                )

                reading_time = max(
                    3.0,
                    word_count / 3.0,
                )

                self.wait(reading_time)

                self.play(
                    FadeOut(point_number),
                    FadeOut(learning_card),
                    run_time=0.5,
                )

        # ==========================================
        # 6. Clear summary
        # ==========================================

        self.clear_scene()

        # ==========================================
        # 7. Final completion screen
        # ==========================================

        completion_title = self.fit_text(
            "Concept Completed",
            font_size=46,
            color=GREEN,
            max_width=frame_width * 0.90,
        )

        completion_items = [
            completion_title
        ]

        if metadata.get(
            "data_source"
        ) == "python_calculation":

            source_text = self.fit_text(
                "Numerical data calculated by Python",
                font_size=26,
                color=YELLOW,
                max_width=frame_width * 0.85,
            )

            completion_items.append(
                source_text
            )

        completion_group = VGroup(
            *completion_items
        ).arrange(
            DOWN,
            buff=0.4,
        )

        self.play(
            FadeIn(completion_group),
            run_time=0.7,
        )

        self.wait(2)
