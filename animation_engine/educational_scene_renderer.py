import json
import os
import math
import textwrap

from pathlib import Path

from manim import *

from stem_engine.visual_quality_engine import (
    plan_display_cards,
)

from animation_engine.instructions.instruction_executor import (
    InstructionExecutor,
)

from stem_engine.scene_instruction_builder import (
    validate_render_instruction,
)
from animation_engine.mechanism_renderer import render_compiled_mechanism


# Vertical short-video configuration.
config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30
config.background_color = "#101827"


class EducationalSceneRenderer(Scene):

    def construct(self):

        package_path = os.environ.get(
            "EDUCATIONAL_SCENE_FILE"
        )

        if not package_path:
            raise ValueError(
                "EDUCATIONAL_SCENE_FILE is missing."
            )

        package = json.loads(
            Path(package_path).read_text(
                encoding="utf-8"
            )
        )

        if package.get("status") not in (
            "voice_ready",
            "adaptive_voice_ready",
        ):
            raise ValueError(
                "A voice-ready package is required."
            )

        number = int(
            os.environ.get(
                "EDUCATIONAL_SCENE_NUMBER", "1"
            )
        )

        count = len(package["scenes"])
        if not 1 <= number <= count:
            raise ValueError(f"Scene number must be between 1 and {count}.")

        self.package = package
        self.scene_number = number

        self.scene_data = package["scenes"][
            number - 1
        ]

        instruction = self.scene_data[
            "animation_instruction"
        ]

        validation = validate_render_instruction(
            instruction
        )

        if not validation["valid"]:
            raise ValueError(validation["errors"])

        self.target_duration = float(
            self.scene_data["duration_seconds"]
        )

        if (
            not math.isfinite(self.target_duration)
            or self.target_duration <= 0
        ):
            raise ValueError(
                "Invalid scene duration."
            )

        self.specification = instruction
        self.scene_config = instruction["config"]

        render_type = instruction["render_type"]

        methods = {
            "animated_title":
                self.render_introduction,

            "element_highlighting":
                self.render_components,

            "component_animation":
                self.render_dynamic_component,

            "model_explanation":
                self.render_model,

            "result_visualization":
                self.render_results,

            "animated_summary":
                self.render_summary,
        }

        from animation_engine.reusable_diagrams import render_reusable_diagram
        from animation_engine.grounded_visuals import render_grounded_support
        from animation_engine.computed_engineering_visuals import render_computed_engineering
        from animation_engine.generalized_production import render_production_model
        from animation_engine.composite_production import render_reviewed_composite
        from animation_engine.dynamic_timeline_renderer import render_dynamic_timeline
        from animation_engine.structured_dynamic_renderer import render_structured_dynamic
        from animation_engine.transformation_renderer import render_compiled_transformation

        # PHASE22A_REQUIRED_MECHANISM
        from stem_engine.renderer_execution_guard import (
            mechanism_requirements,
        )

        required_mechanism = mechanism_requirements(
            self.scene_data, self.package
        )

        if required_mechanism is not None:

            if not render_compiled_mechanism(self):
                raise RuntimeError(
                    "Required mechanism animation failed."
                )

        elif (
            not render_selected_visual(self)
            and not render_reusable_diagram(self)
            and not render_computed_engineering(self)
            and not render_production_model(self)
            and not render_grounded_support(self)
            and not render_reviewed_composite(self)
            and not render_dynamic_timeline(self)
            and not render_structured_dynamic(self)
            and not render_compiled_transformation(self)
            and not __import__('animation_engine.object_scene_renderer', fromlist=['render_object_scene']).render_object_scene(self)
            and not __import__('animation_engine.connected_system_renderer', fromlist=['render_connected_system']).render_connected_system(self)
            and not __import__('animation_engine.relationship_visual_renderer', fromlist=['render_relationship_visual']).render_relationship_visual(self)
            and not render_simple_dynamic_fallback(self)
        ):
            methods[render_type]()

        # Extend the scene if narration is longer
        # than the completed animation.
        remaining = (
            self.target_duration
            - self.renderer.time
        )

        if remaining > 1 / config.frame_rate:
            self.wait(remaining)

        print(
            "[EDUCATIONAL RENDERER] Scene:",
            number,
        )

        print(
            "[EDUCATIONAL RENDERER] Target:",
            self.target_duration,
        )

        print(
            "[EDUCATIONAL RENDERER] Rendered:",
            self.renderer.time,
        )

        if (
            self.renderer.time
            > self.target_duration + 0.1
        ):
            print(
                "[WARNING] Animation exceeds "
                "the narration duration."
            )


    def make_text(
        self,
        content,
        font_size=32,
        color=WHITE,
        max_width=3.8,
        wrap_width=26,
    ):

        wrapped = textwrap.fill(
            str(content),
            width=wrap_width,
        )

        label = Text(
            wrapped,
            font_size=font_size,
            color=color,
        )

        if label.width > max_width:
            label.scale_to_fit_width(
                max_width
            )

        return label



    # ADAPTIVE_SAFE_LAYOUT_V1

    def validate_layout_bounds(
        self,
        group,
        top,
        bottom,
        side_margin=0.25,
    ):

        tolerance = 0.001

        left_limit = (
            -config.frame_width / 2 + side_margin
        )

        right_limit = (
            config.frame_width / 2 - side_margin
        )

        if group.get_top()[1] > top + tolerance:
            raise ValueError(
                "Layout exceeds upper boundary."
            )

        if group.get_bottom()[1] < bottom - tolerance:
            raise ValueError(
                "Layout exceeds lower boundary."
            )

        if group.get_left()[0] < left_limit - tolerance:
            raise ValueError(
                "Layout exceeds left boundary."
            )

        if group.get_right()[0] > right_limit + tolerance:
            raise ValueError(
                "Layout exceeds right boundary."
            )

        return True

    def fit_content_to_safe_area(
        self,
        group,
        top_padding=0.35,
        bottom_margin=0.55,
        side_margin=0.25,
    ):

        top = getattr(
            self,
            "_content_top",
            config.frame_height / 2 - 1.8,
        ) - top_padding

        bottom = (
            -config.frame_height / 2
            + bottom_margin
        )

        available_height = top - bottom

        available_width = (
            config.frame_width - 2 * side_margin
        )

        if available_height <= 0:
            raise ValueError(
                "No available content height."
            )

        if available_width <= 0:
            raise ValueError(
                "No available content width."
            )

        if group.width > available_width:
            group.scale_to_fit_width(
                available_width
            )

        if group.height > available_height:
            group.scale_to_fit_height(
                available_height
            )

        group.move_to(
            UP * ((top + bottom) / 2)
        )

        self.validate_layout_bounds(
            group,
            top,
            bottom,
            side_margin,
        )

        print(
            "[SAFE LAYOUT]",
            "Top:", round(top, 3),
            "| Bottom:", round(bottom, 3),
            "| Height:", round(group.height, 3),
        )

        return group

    def create_header(self, title):

        subject = self.make_text(
            f"{self.package['subject']} | "
            f"{self.scene_number}/{len(self.package['scenes'])}",
            font_size=18,
            color=BLUE_B,
            wrap_width=40,
        )

        subject.to_edge(UP, buff=0.25)

        heading = self.make_text(
            title,
            font_size=34,
            wrap_width=24,
        )

        heading.next_to(
            subject,
            DOWN,
            buff=0.3,
        )

        self.play(
            FadeIn(subject),
            FadeIn(heading),
            run_time=0.5,
        )

        header = VGroup(subject, heading)

        self._content_top = float(
            header.get_bottom()[1]
        )

        return header


    def create_card(
        self,
        content,
        color=BLUE,
        font_size=28,
    ):

        label = self.make_text(
            content,
            font_size=font_size,
            max_width=3.25,
            wrap_width=25,
        )

        rectangle = RoundedRectangle(
            width=3.8,
            height=max(
                0.75,
                label.height + 0.4,
            ),
            corner_radius=0.15,
            stroke_color=color,
            stroke_width=1.5,
            fill_color="#1e293b",
            fill_opacity=1,
        )

        label.move_to(rectangle)

        return VGroup(rectangle, label)


    def show_cards(
        self,
        lines,
        color=BLUE,
        font_size=28,
    ):

        if not lines:
            return

        # ADAPTIVE_VISUAL_PACING_V1

        available = max(
            1 / config.frame_rate,
            self.target_duration - self.renderer.time,
        )

        pacing = plan_display_cards(
            lines,
            available,
            role=self.scene_data.get("role", ""),
        )

        lines = pacing["selected_lines"]

        print("[VISUAL PACING]", pacing)

        if not lines:
            return

        cards = VGroup(
            *[
                self.create_card(
                    line,
                    color=color,
                    font_size=font_size,
                )
                for line in lines
            ]
        )

        cards.arrange(
            DOWN,
            buff=0.22,
        )

        self.fit_content_to_safe_area(
            cards,
            top_padding=0.35,
            bottom_margin=0.55,
        )

        remaining = max(
            0.2,
            self.target_duration
            - self.renderer.time,
        )

        if pacing["reveal_mode"] == "simultaneous":

            reveal_time = min(
                0.4,
                remaining * 0.15,
            )

            reveal_time = max(
                1 / config.frame_rate,
                reveal_time,
            )

            self.play(
                FadeIn(cards),
                run_time=reveal_time,
            )

            hold_time = remaining - reveal_time

            if hold_time > 1 / config.frame_rate:
                self.wait(hold_time)

            return

        time_per_card = (
            remaining / len(cards)
        )

        for card in cards:

            reveal_time = max(
                1 / config.frame_rate,
                min(0.6, time_per_card * 0.3),
            )

            self.play(
                FadeIn(
                    card,
                    shift=UP * 0.15,
                ),
                run_time=reveal_time,
            )

            hold_time = max(
                0,
                time_per_card - reveal_time,
            )

            if hold_time > 1 / config.frame_rate:
                self.wait(hold_time)


    def render_introduction(self):

        self.create_header(
            self.package["topic"]
        )

        subtitle = self.make_text(
            "Visual Learning",
            font_size=26,
            color=BLUE_B,
        )

        subtitle.next_to(
            UP * self._content_top,
            DOWN,
            buff=0.25,
        )

        self._content_top = float(
            subtitle.get_bottom()[1]
        )

        self.play(
            FadeIn(subtitle),
            run_time=0.5,
        )

        source = self.package.get("source_instruction")

        if not isinstance(source, dict):
            source = self.scene_config.get(
                "component_instruction"
            )

        if not isinstance(source, dict):
            self.show_cards(
                self.scene_config.get("lines", []),
                color=BLUE_B,
                font_size=26,
            )
            return

        component = source.get("component_type")

        if component == "motion":

            circle = Circle(
                radius=0.23,
                color=YELLOW,
                fill_opacity=1,
            )

            circle.move_to(UP * 0.65)

            path = DashedLine(
                UP * 0.65,
                DOWN * 1.8,
                color=GREY,
            )

            self.play(
                Create(path),
                FadeIn(circle),
                run_time=0.6,
            )

            self.play(
                circle.animate.move_to(
                    DOWN * 1.8
                ),
                run_time=1.5,
                rate_func=smooth,
            )

        else:

            symbol = VGroup(
                Circle(
                    radius=0.55,
                    color=BLUE,
                ),
                Circle(
                    radius=0.3,
                    color=TEAL,
                ),
                Dot(
                    color=YELLOW
                ),
            )

            symbol.move_to(DOWN * 0.4)

            self.play(
                Create(symbol),
                run_time=1.0,
            )

            self.play(
                symbol.animate.scale(1.25),
                run_time=0.6,
            )

        message = self.make_text(
            "Understand the concept step by step",
            font_size=24,
            color=GREY_A,
        )

        message.to_edge(DOWN, buff=0.6)

        self.play(
            FadeIn(message),
            run_time=0.5,
        )


    def render_components(self):

        self.create_header(
            self.scene_data.get("scene_title") or "Core Components"
        )

        self.show_cards(
            self.scene_config["lines"],
            color=BLUE,
        )


    def render_dynamic_component(self):

        from copy import deepcopy

        instruction = deepcopy(
            self.scene_config[
                "component_instruction"
            ]
        )

        component = instruction[
            "component_type"
        ]

        settings = instruction["config"]

        # Fit existing motion coordinates
        # into the vertical canvas.
        if component == "motion":

            self.create_header(
                "Working Mechanism"
            )

            points = settings["points"]

            xs = [
                point[0] for point in points
            ]

            ys = [
                point[1] for point in points
            ]

            x_span = max(xs) - min(xs)
            y_span = max(ys) - min(ys)

            scale = min(
                3.1 / max(x_span, 0.001),
                4.5 / max(y_span, 0.001),
            )

            center_x = (
                max(xs) + min(xs)
            ) / 2

            center_y = (
                max(ys) + min(ys)
            ) / 2

            settings["points"] = [
                [
                    (x - center_x) * scale,
                    (y - center_y) * scale - 0.45,
                ]
                for x, y in points
            ]

            settings["duration"] = max(
                0.5,
                self.target_duration
                - self.renderer.time
                - 1.2,
            )

        elif component == "graph":

            settings["x_length"] = 3.2
            settings["y_length"] = 3.8

            available_time = (
                self.target_duration
                - self.renderer.time
            )

            settings["total_duration"] = (
                available_time
            )

            settings["duration"] = max(
                0.5,
                available_time * 0.35,
            )

        elif component == "network":

            available_time = (
                self.target_duration
                - self.renderer.time
            )

            settings["total_duration"] = (
                available_time
            )

            settings["duration"] = max(
                0.5,
                available_time * 0.5,
            )

        
        elif component == "process":

            settings["layout"] = "vertical"

            available_time = (
                self.target_duration
                - self.renderer.time
            )

            settings["total_duration"] = (
                available_time
            )

            settings["duration"] = max(
                0.5,
                available_time * 0.5,
            )

            # Forward measured segment timings
            # from the educational voice package.

            segment_timings = self.scene_config.get(
                "segment_timings"
            )

            if segment_timings is not None:

                settings["segment_timings"] = deepcopy(
                    segment_timings
                )

                print(
                    "[EDUCATIONAL RENDERER] "
                    "Segment synchronization enabled."
                )

                print(
                    "[EDUCATIONAL RENDERER] "
                    "Segments:",
                    len(segment_timings),
                )


        executor = InstructionExecutor()

        executor.execute(
            self,
            instruction,
        )


    def render_model(self):

        self.create_header(
            "Mathematical or Logical Model"
        )

        self.show_cards(
            self.scene_config["lines"],
            color=YELLOW,
            font_size=26,
        )


    def render_results(self):

        self.create_header(
            "Worked Example"
        )

        self.show_cards(
            self.scene_config["lines"],
            color=GREEN,
            font_size=30,
        )


    def render_summary(self):

        self.create_header(
            "Key Takeaways"
        )

        self.show_cards(
            self.scene_config["lines"],
            color=TEAL,
            font_size=27,
        )



# PHASE22_SIMPLE_DYNAMIC_FALLBACK

def render_simple_dynamic_fallback(scene):

    from manim import (
        Text, RoundedRectangle, VGroup, Dot,
        FadeIn, FadeOut, Indicate, AnimationGroup,
        UP, DOWN, BLUE, TEAL, YELLOW, WHITE
    )

    import re

    data = scene.scene_data

    role = data.get("role", "")

    if role in ("introduction", "summary"):
        return False

    route = data.get("scientific_route") or {}

    if route.get("scientific_animation"):
        return False

    if route.get("selected_dimension") == "3d":
        return False

    if data.get("visual_strategy") != "text":
        return False

    if len(data.get("narration_segments") or []) > 1:
        return False

    duration = float(scene.target_duration)

    if duration < 6:
        return False

    narration = data.get("narration", "")

    def normalize(value):
        return " ".join(
            re.findall(r"\w+", value.casefold())
        )

    normalized_narration = normalize(narration)

    rejected = {
        "first", "next", "then", "finally",
        "recap", "summary", "introduction",
        "components", "overview", "definition"
    }

    labels = []

    for value in data.get("display_content", []):

        if not isinstance(value, str):
            continue

        value = value.strip()

        key = normalize(value)

        if not key or key in rejected:
            continue

        if not 1 <= len(value.split()) <= 7:
            continue

        if len(value) > 65:
            continue

        if not re.search(
            r"\b" + re.escape(key) + r"\b",
            normalized_narration
        ):
            continue

        if key not in [
            normalize(label) for label in labels
        ]:
            labels.append(value)

    labels = labels[:4]

    if len(labels) < 2:
        return False

    def fit(text, size, width):

        obj = Text(text, font_size=size, color=WHITE)

        if obj.width > width:
            obj.scale_to_fit_width(width)

        return obj

    title = fit(
        data.get("scene_title", "Key concepts"),
        32,
        3.9
    ).move_to(UP * 2.9)

    subtitle = fit(
        "Concept visualization", 20, 3.5
    ).next_to(title, DOWN, buff=0.2)

    cards = VGroup()

    colors = [BLUE, TEAL, YELLOW, BLUE]

    for index, label in enumerate(labels):

        box = RoundedRectangle(
            width=3.35,
            height=0.85,
            corner_radius=0.15,
            color=colors[index],
            fill_opacity=0.12
        )

        text = fit(label, 26, 2.9)

        text.move_to(box)

        cards.add(VGroup(box, text))

    cards.arrange(DOWN, buff=0.32)

    cards.move_to(DOWN * 0.15)

    scene.play(
        FadeIn(title),
        FadeIn(subtitle),
        run_time=0.8
    )

    scene.play(
        AnimationGroup(
            *[
                FadeIn(card, shift=UP * 0.2)
                for card in cards
            ],
            lag_ratio=0.2
        ),
        run_time=1.2
    )

    marker = Dot(
        radius=0.065,
        color=YELLOW
    )

    marker.next_to(cards[0], direction=UP, buff=0.08)

    scene.play(FadeIn(marker), run_time=0.3)

    remaining = duration - 3.0

    per_card = remaining / len(cards)

    # Highlight concepts in their narration order.
    # No invented causal or scientific connections.

    ordered_cards = sorted(
        zip(labels, cards),
        key=lambda item:
            normalized_narration.find(
                normalize(item[0])
            )
    )

    for label, card in ordered_cards:

        scene.play(
            marker.animate.next_to(
                card, UP, buff=0.08
            ),
            run_time=per_card * 0.25
        )

        scene.play(
            Indicate(
                card,
                color=YELLOW,
                scale_factor=1.06
            ),
            run_time=per_card * 0.45
        )

        scene.wait(per_card * 0.30)

    scene.play(
        FadeOut(marker),
        FadeOut(cards),
        FadeOut(title),
        FadeOut(subtitle),
        run_time=0.7
    )

    print(
        "[SIMPLE_DYNAMIC_RENDERED]",
        data.get("scene_number"),
        flush=True
    )

    return True



# UNIFIED_VISUAL_EXECUTION_A13

from animation_engine.unified_visual_executor import (
    render_selected_visual
)
