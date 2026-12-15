
import json
import textwrap

from pathlib import Path

from manim import *

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)

from animation_engine.visual_objects.composition import (
    compose_visual_objects,
)

from animation_engine.visual_objects.relationships import (
    detect_object_relationships,
)

from animation_engine.visual_objects.movements import (
    animate_relationships,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30
config.background_color = "#101827"


def make_text(
    content,
    font_size=28,
    color=WHITE,
    wrap_width=28,
    max_height=0.8,
):

    wrapped = textwrap.fill(
        str(content),
        width=wrap_width,
    )

    mob = Text(
        wrapped,
        font_size=font_size,
        color=color,
    )

    if mob.width > 3.8:

        mob.scale_to_fit_width(3.8)

    if mob.height > max_height:

        mob.scale_to_fit_height(max_height)

    return mob


class DynamicEducationalVisualDemo(Scene):

    def construct(self):

        # -----------------------------------
        # 1. Load existing educational package
        # -----------------------------------

        path = Path(
            "outputs/educational_scenes/"
            "photosynthesis_segment_voice_ready.json"
        )

        package = json.loads(
            path.read_text(
                encoding="utf-8"
            )
        )

        topic = package["topic"]

        scene_data = package["scenes"][2]

        stages = package[
            "source_instruction"
        ]["config"]["stages"]

        segments = scene_data[
            "narration_segments"
        ]

        if len(stages) != len(segments):

            raise ValueError(
                "Stage and narration count mismatch."
            )

        fps = float(config.frame_rate)

        target_duration = float(
            scene_data["duration_seconds"]
        )

        print(
            "[DYNAMIC VISUAL] Topic:",
            topic,
        )

        print(
            "[DYNAMIC VISUAL] Target duration:",
            target_duration,
        )

        # -----------------------------------
        # 2. Persistent title and progress bar
        # -----------------------------------

        title = make_text(
            topic,
            font_size=36,
            color=BLUE,
        )

        title.to_edge(
            UP,
            buff=0.35,
        )

        progress = VGroup()

        for _ in stages:

            bar = Rectangle(
                width=3.5 / len(stages) * 0.85,
                height=0.07,
                stroke_width=0,
                fill_color=GREY,
                fill_opacity=0.5,
            )

            progress.add(bar)

        progress.arrange(
            RIGHT,
            buff=0.12,
        )

        progress.to_edge(
            DOWN,
            buff=0.25,
        )

        self.add(title, progress)

        origin = self.renderer.time

        previous_group = None

        total_movements = 0

        # -----------------------------------
        # 3. Generate each stage automatically
        # -----------------------------------

        for index, (stage, segment) in enumerate(
            zip(stages, segments)
        ):

            if (
                stage["label"].strip().casefold()
                != segment["label"].strip().casefold()
            ):

                raise ValueError(
                    "Stage and narration label mismatch."
                )

            target_end = origin + (
                round(
                    float(
                        segment["end_time_seconds"]
                    ) * fps
                ) / fps
            )

            actual_start = (
                self.renderer.time - origin
            )

            # Automatic object selection

            selection = select_visual_objects(
                topic=topic,
                stage_label=stage["label"],
                stage_description=stage["description"],
                narration=segment["narration"],
            )

            # Automatic composition

            composition = compose_visual_objects(
                selection,
                layout="auto",
            )

            # Automatic relationship detection

            relationship_result = (
                detect_object_relationships(
                    selection,
                    stage_description=stage["description"],
                    narration=segment["narration"],
                )
            )

            relationships = relationship_result[
                "relationships"
            ]

            print(
                "\n[DYNAMIC VISUAL] Stage:",
                index + 1,
                stage["label"],
            )

            print(
                "[DYNAMIC VISUAL] Objects:",
                composition["object_count"],
            )

            print(
                "[DYNAMIC VISUAL] Layout:",
                composition["layout"],
            )

            print(
                "[DYNAMIC VISUAL] Relationships:",
                len(relationships),
            )

            # --------------------------------
            # 4. Create stage text
            # --------------------------------

            stage_title = make_text(
                f"Stage {index + 1}: "
                f"{stage['label']}",
                font_size=26,
                color=YELLOW,
                max_height=0.55,
            )

            stage_title.next_to(
                title,
                DOWN,
                buff=0.25,
            )

            description = make_text(
                stage["description"],
                font_size=24,
                max_height=0.75,
            )

            description.to_edge(
                DOWN,
                buff=0.65,
            )

            visuals = composition["group"]

            current_group = VGroup(
                stage_title,
                description,
                visuals,
            )

            # Remove previous stage without
            # consuming additional narration time.

            if previous_group is not None:

                self.remove(previous_group)

            remaining_frames = round(
                (target_end - self.renderer.time)
                * fps
            )

            if remaining_frames < 1:

                raise ValueError(
                    "Insufficient stage duration."
                )

            reveal_frames = min(
                round(0.4 * fps),
                max(1, remaining_frames // 5),
            )

            self.play(
                FadeIn(current_group),
                progress[index].animate.set_fill(
                    GREEN,
                    opacity=1,
                ),
                run_time=reveal_frames / fps,
            )

            # --------------------------------
            # 5. Execute automatic movements
            # --------------------------------

            remaining_frames = round(
                (target_end - self.renderer.time)
                * fps
            )

            # Reserve a short final hold so
            # the viewer can observe the result.

            hold_frames = min(
                round(0.4 * fps),
                remaining_frames // 5,
            )

            movement_frames = (
                remaining_frames - hold_frames
            )

            if (
                relationships
                and composition["status"]
                == "composition_ready"
                and movement_frames
                >= len(relationships) * 3
            ):

                movement_report = (
                    animate_relationships(
                        scene=self,
                        composition=composition,
                        relationships=relationships,
                        total_duration=(
                            movement_frames / fps
                        ),
                    )
                )

                total_movements += (
                    movement_report["movement_count"]
                )

                print(
                    "[DYNAMIC VISUAL] Movement report:",
                    movement_report,
                )

            else:

                print(
                    "[DYNAMIC VISUAL] "
                    "Static visual fallback."
                )

            # --------------------------------
            # 6. Match exact narration boundary
            # --------------------------------

            remaining_frames = round(
                (target_end - self.renderer.time)
                * fps
            )

            if remaining_frames > 0:

                self.wait(
                    remaining_frames / fps
                )

            actual_end = (
                self.renderer.time - origin
            )

            expected_end = float(
                segment["end_time_seconds"]
            )

            difference = (
                actual_end - expected_end
            )

            print(
                "[DYNAMIC VISUAL] Actual start:",
                round(actual_start, 6),
            )

            print(
                "[DYNAMIC VISUAL] Actual end:",
                round(actual_end, 6),
            )

            print(
                "[DYNAMIC VISUAL] Expected end:",
                round(expected_end, 6),
            )

            print(
                "[DYNAMIC VISUAL] Timing difference:",
                round(difference, 6),
            )

            if abs(difference) > 0.10:

                raise ValueError(
                    "Stage synchronization exceeded "
                    "the allowed tolerance."
                )

            previous_group = current_group

        # -----------------------------------
        # 7. Final validation
        # -----------------------------------

        rendered_duration = (
            self.renderer.time - origin
        )

        difference = (
            rendered_duration - target_duration
        )

        print("\n" + "=" * 60)

        print("DYNAMIC VISUAL ANIMATION REPORT")

        print("=" * 60)

        print(
            "Stages:",
            len(stages),
        )

        print(
            "Executed movements:",
            total_movements,
        )

        print(
            "Target duration:",
            target_duration,
        )

        print(
            "Rendered duration:",
            round(rendered_duration, 6),
        )

        print(
            "Duration difference:",
            round(difference, 6),
        )

        print(
            "Additional AI calls: 0"
        )

        if abs(difference) > 0.10:

            raise ValueError(
                "Final animation duration mismatch."
            )

        print(
            "Status: DYNAMIC ANIMATION COMPLETED"
        )
