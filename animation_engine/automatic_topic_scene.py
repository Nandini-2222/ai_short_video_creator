"""
Automatic Topic-Based Educational Animation.

Accepts a topic dynamically and generates an animation
using the existing educational instruction engine.
"""

import os
import sys
from pathlib import Path

from manim import *

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from stem_engine.instruction_generator import (
    generate_animation_instruction,
)

from animation_engine.instructions.instruction_executor import (
    InstructionExecutor,
)


class AutomaticTopicScene(Scene):

    def construct(self):

        # =====================================
        # 1. Read user topic
        # =====================================

        topic = os.environ.get(
            "EDUCATIONAL_TOPIC", ""
        ).strip()

        if not topic:

            raise ValueError(
                "Please provide an educational topic "
                "using the EDUCATIONAL_TOPIC variable."
            )

        print("\n" + "=" * 50)
        print("AUTOMATIC EDUCATIONAL ANIMATION")
        print("=" * 50)

        print("User Topic:", topic)

        # =====================================
        # 2. Generate animation instruction
        # =====================================

        result = generate_animation_instruction(
            topic,
            dimension="2d",
        )

        if result["status"] != "success":

            raise ValueError(
                result.get("message")
                or str(result.get("errors"))
                or result["status"]
            )

        concept_name = result["concept_name"]

        subject = result["subject"]

        instruction = result["instruction"]

        component_type = result["component_type"]

        print("Concept:", concept_name)
        print("Subject:", subject)
        print("Component:", component_type)
        print("Instruction generated successfully")

        # =====================================
        # 3. Create educational introduction
        # =====================================

        title = Text(
            concept_name,
            font_size=38,
            color=BLUE,
        )

        subject_text = Text(
            subject,
            font_size=24,
            color=WHITE,
        )

        subtitle = Text(
            "Dynamic Educational Visualization",
            font_size=22,
            color=GREEN,
        )

        intro = VGroup(
            title,
            subject_text,
            subtitle,
        ).arrange(
            DOWN,
            buff=0.5,
        )

        if intro.width > config.frame_width - 1:

            intro.scale_to_fit_width(
                config.frame_width - 1
            )

        self.play(Write(intro))

        self.wait(2)

        self.play(FadeOut(intro))

        # =====================================
        # 4. Prepare animation scene
        # =====================================

        if component_type == "motion":

            heading = Text(
                concept_name,
                font_size=32,
            ).to_edge(UP)

            self.play(Write(heading))

        # =====================================
        # 5. Automatically execute instruction
        # =====================================

        executor = InstructionExecutor()

        execution_result = executor.execute(
            self,
            instruction,
        )

        print(
            "Selected Component:",
            execution_result["selected_component"],
        )

        print("Animation executed successfully")

        self.wait(2)

        # =====================================
        # 6. Clear completed animation
        # =====================================

        objects = list(self.mobjects)

        if objects:

            self.play(
                *[
                    FadeOut(obj)
                    for obj in objects
                ]
            )

        # =====================================
        # 7. Display educational summary
        # =====================================

        metadata = instruction.get("metadata", {})

        simulation_results = metadata.get(
            "simulation_results", {}
        )

        learning_takeaways = metadata.get(
            "learning_takeaways", []
        )

        if simulation_results:

            summary_title = "Calculated Results"

        else:

            summary_title = "Key Learning Takeaways"

        summary_items = [

            Text(
                summary_title,
                font_size=34,
                color=GREEN,
            )

        ]

        formula = metadata.get(
            "formula",
            metadata.get("objective_function"),
        )

        if formula:

            summary_items.append(

                Text(
                    formula,
                    font_size=24,
                    color=YELLOW,
                )

            )

        # Display numerical simulation results

        for key, value in list(
            simulation_results.items()
        )[:5]:

            label = key.replace(
                "_", " "
            ).title()

            if isinstance(value, float):

                value = f"{value:.6g}"

            summary_items.append(

                Text(
                    f"{label}: {value}",
                    font_size=22,
                )

            )

        # Display non-numerical educational takeaways

        if not simulation_results:

            if not learning_takeaways:

                learning_takeaways = result.get(
                    "topic_result", {}
                ).get(
                    "learning_objectives", []
                )

            for takeaway in learning_takeaways[:5]:

                summary_items.append(

                    Text(
                        takeaway,
                        font_size=23,
                        color=WHITE,
                    )

                )

        summary = VGroup(
            *summary_items
        ).arrange(
            DOWN,
            buff=0.35,
        )

        if summary.width > config.frame_width - 1:

            summary.scale_to_fit_width(
                config.frame_width - 1
            )

        if summary.height > config.frame_height - 1:

            summary.scale_to_fit_height(
                config.frame_height - 1
            )

        self.play(Write(summary))

        self.wait(3)

        print("\n" + "=" * 50)
        print("AUTOMATIC ANIMATION SUCCESSFUL")
        print("=" * 50)