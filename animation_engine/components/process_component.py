"""
Reusable Educational Process Animation Component.

Supports animated sequential processes across
science, engineering and educational subjects.
"""

from manim import (
    Text,
    VGroup,
    RoundedRectangle,
    Arrow,
    Dot,
    FadeIn,
    FadeOut,
    Create,
    Write,
    MoveAlongPath,
    Indicate,
    linear,
    config as manim_config,
    BLUE,
    GREEN,
    YELLOW,
    WHITE,
    RED,
    ORANGE,
    PURPLE,
    RIGHT,
    LEFT,
    UP,
    DOWN,
)

from .base_component import BaseAnimationComponent


class ProcessComponent(BaseAnimationComponent):

    component_type = "process"

    supported_dimensions = ("2d",)

    COLORS = {
        "blue": BLUE,
        "green": GREEN,
        "yellow": YELLOW,
        "white": WHITE,
        "red": RED,
        "orange": ORANGE,
        "purple": PURPLE,
    }

    # =========================================
    # 1. Validate process configuration
    # =========================================

    def validate_config(self):

        self.require_fields("stages")

        stages = self.config["stages"]

        if not isinstance(stages, list):

            raise TypeError(
                "Stages must be a list."
            )

        if not 2 <= len(stages) <= 8:

            raise ValueError(
                "A process must contain "
                "between 2 and 8 stages."
            )

        self.stages = []

        stage_ids = set()

        for index, stage in enumerate(stages):

            if not isinstance(stage, dict):

                raise TypeError(
                    f"Stage {index + 1} "
                    "must be a dictionary."
                )

            stage_id = stage.get(
                "id",
                f"stage_{index + 1}",
            )

            label = stage.get("label", "")

            description = stage.get(
                "description", ""
            )

            color = stage.get(
                "color", "blue"
            )

            if (
                not isinstance(stage_id, str)
                or not stage_id.strip()
            ):

                raise ValueError(
                    "Stage ID must be a "
                    "non-empty string."
                )

            if stage_id in stage_ids:

                raise ValueError(
                    f"Duplicate stage ID: {stage_id}"
                )

            stage_ids.add(stage_id)

            if (
                not isinstance(label, str)
                or not label.strip()
            ):

                raise ValueError(
                    f"Stage {index + 1} "
                    "requires a valid label."
                )

            if len(label) > 60:

                raise ValueError(
                    "Stage labels must not "
                    "exceed 60 characters."
                )

            if not isinstance(description, str):

                raise TypeError(
                    "Stage description "
                    "must be a string."
                )

            if len(description) > 180:

                raise ValueError(
                    "Stage descriptions must not "
                    "exceed 180 characters."
                )

            if (
                not isinstance(color, str)
                or color not in self.COLORS
            ):

                raise ValueError(
                    f"Unsupported stage color: {color}"
                )

            self.stages.append({

                "id": stage_id,

                "label": label.strip(),

                "description": description,

                "color": color,

            })

        # Validate title

        self.title = self.config.get(
            "title",
            "Educational Process",
        )

        if (
            not isinstance(self.title, str)
            or not self.title.strip()
        ):

            raise ValueError(
                "Title must be a non-empty string."
            )

        # Validate layout

        self.layout = self.config.get(
            "layout",
            "horizontal",
        )

        if self.layout not in (
            "horizontal",
            "vertical",
        ):

            raise ValueError(
                "Layout must be horizontal "
                "or vertical."
            )

        # Validate animation settings

        self.animate_flow = self.config.get(
            "animate_flow", True
        )

        self.show_descriptions = self.config.get(
            "show_descriptions", True
        )

        for name, value in (

            ("animate_flow", self.animate_flow),

            ("show_descriptions",
             self.show_descriptions),

        ):

            if not isinstance(value, bool):

                raise TypeError(
                    f"{name} must be True or False."
                )

        self.duration = self.get_duration()

        return True

    # =========================================
    # 2. Create a stage
    # =========================================

    def create_stage(self, stage):

        color = self.COLORS[stage["color"]]

        rectangle = RoundedRectangle(

            width=2.6,

            height=1.2,

            corner_radius=0.15,

            color=color,

            fill_color=color,

            fill_opacity=0.15,

        )

        label = Text(

            stage["label"],

            font_size=24,

            color=WHITE,

        )

        if label.width > rectangle.width - 0.3:

            label.scale_to_fit_width(
                rectangle.width - 0.3
            )

        if label.height > rectangle.height - 0.2:

            label.scale_to_fit_height(
                rectangle.height - 0.2
            )

        label.move_to(rectangle.get_center())

        return VGroup(rectangle, label)

    # =========================================
    # 3. Create process layout
    # =========================================

    def create_process_layout(self):

        nodes = VGroup(

            *[
                self.create_stage(stage)
                for stage in self.stages
            ]

        )

        direction = (
            RIGHT
            if self.layout == "horizontal"
            else DOWN
        )

        nodes.arrange(
            direction,
            buff=0.65,
        )

        available_width = (
            manim_config.frame_width - 1.0
        )

        available_height = (
            manim_config.frame_height - 3.0
        )

        if nodes.width > available_width:

            nodes.scale_to_fit_width(
                available_width
            )

        if nodes.height > available_height:

            nodes.scale_to_fit_height(
                available_height
            )

        nodes.move_to(UP * 0.2)

        arrows = VGroup()

        for index in range(len(nodes) - 1):

            current_node = nodes[index]

            next_node = nodes[index + 1]

            if self.layout == "horizontal":

                start = current_node.get_right()

                end = next_node.get_left()

            else:

                start = current_node.get_bottom()

                end = next_node.get_top()

            arrow = Arrow(

                start=start,

                end=end,

                buff=0.05,

                color=WHITE,

                stroke_width=3,

                max_tip_length_to_length_ratio=0.25,

            )

            arrows.add(arrow)

        return nodes, arrows

    # =========================================
    # 4. Create stage description
    # =========================================

    def create_description(self, stage):

        description = stage["description"]

        if not description.strip():

            return None

        text = Text(

            description,

            font_size=23,

            color=WHITE,

        )

        maximum_width = (
            manim_config.frame_width - 1
        )

        if text.width > maximum_width:

            text.scale_to_fit_width(
                maximum_width
            )

        if text.height > 0.8:

            text.scale_to_fit_height(0.8)

        text.to_edge(
            DOWN,
            buff=0.5,
        )

        return text

    # =========================================
    # 5. Render the process animation
    # =========================================

    def render(self, scene):

        title = Text(

            self.title,

            font_size=34,

            color=BLUE,

        )

        if title.width > manim_config.frame_width - 1:

            title.scale_to_fit_width(
                manim_config.frame_width - 1
            )

        title.to_edge(UP)

        nodes, arrows = (
            self.create_process_layout()
        )

        scene.play(

            Write(title),

            run_time=0.7,

        )

        scene.play(

            FadeIn(nodes),

            run_time=0.8,

        )

        scene.play(

            Create(arrows),

            run_time=0.8,

        )

        stage_duration = (
            self.duration / len(self.stages)
        )

        for index, stage in enumerate(
            self.stages
        ):

            node = nodes[index]

            color = self.COLORS[
                stage["color"]
            ]

            description = None

            # Highlight current stage

            scene.play(

                node[0].animate.set_fill(
                    color,
                    opacity=0.55,
                ),

                run_time=0.3,

            )

            scene.play(

                Indicate(
                    node,
                    color=YELLOW,
                ),

                run_time=0.5,

            )

            # Display stage description

            if self.show_descriptions:

                description = (
                    self.create_description(stage)
                )

                if description is not None:

                    scene.play(

                        FadeIn(description),

                        run_time=0.3,

                    )

            scene.wait(stage_duration)

            if description is not None:

                scene.play(

                    FadeOut(description),

                    run_time=0.3,

                )

            # Animate flow to the next stage

            if (
                self.animate_flow
                and index < len(arrows)
            ):

                arrow = arrows[index]

                marker = Dot(

                    arrow.get_start(),

                    radius=0.08,

                    color=YELLOW,

                )

                scene.add(marker)

                scene.play(

                    MoveAlongPath(
                        marker,
                        arrow,
                    ),

                    run_time=0.6,

                    rate_func=linear,

                )

                scene.remove(marker)

            # Mark completed stage

            scene.play(

                node[0].animate.set_fill(

                    color,

                    opacity=0.25,

                ),

                run_time=0.3,

            )

        scene.wait(0.5)

        return {

            "title": title,

            "nodes": nodes,

            "arrows": arrows,

            "metadata": self.get_metadata(),

        }

    # =========================================
    # 6. Return process metadata
    # =========================================

    def get_metadata(self):

        metadata = super().get_metadata()

        metadata.update({

            "title": self.title,

            "layout": self.layout,

            "stage_count": len(self.stages),

            "stage_labels": [

                stage["label"]

                for stage in self.stages

            ],

            "connection_count": (
                len(self.stages) - 1
            ),

            "animate_flow": self.animate_flow,

            "show_descriptions": (
                self.show_descriptions
            ),

        })

        return metadata

    
    
    
    def render(self, scene):

        # Use measured narration timings when available.
        if "segment_timings" in self.config:

            from animation_engine.components.synchronized_process import (
                render_synchronized_process,
            )

            return render_synchronized_process(
                scene,
                self,
            )

        import textwrap


        from manim import (
            Text,
            VGroup,
            RoundedRectangle,
            Rectangle,
            FadeIn,
            FadeOut,
            WHITE,
            BLUE,
            GREEN,
            YELLOW,
            GREY,
            UP,
            DOWN,
            config,
        )

        from animation_engine.timing_manager import (
            AnimationTimingManager,
        )

        # ==========================================
        # 1. Responsive screen dimensions
        # ==========================================

        frame_width = config.frame_width
        frame_height = config.frame_height

        portrait = frame_height > frame_width

        card_width = frame_width * 0.84
        card_height = frame_height * 0.23

        total_stages = len(self.stages)

        # ==========================================
        # 2. Allocate complete animation duration
        # ==========================================

        budget = self.config.get("total_duration")

        if budget is not None:

            weights = {
                "title": 0.5,
                "completion": 0.4,
                "final_hold": 0.5,
            }

            for index, stage in enumerate(self.stages):

                description_text = stage.get(
                    "description", ""
                )

                word_count = len(
                    description_text.split()
                )

                weights[f"reveal_{index}"] = 0.5

                weights[f"hold_{index}"] = max(
                    2.0,
                    word_count / 3.0,
                )

                weights[f"exit_{index}"] = 0.3

            manager = AnimationTimingManager(
                total_duration=budget,
                fps=config.frame_rate,
                reserve_frames=2,
            )

            timings = manager.allocate(weights)

        else:

            timings = {
                "title": 1.0,
                "completion": 0.6,
                "final_hold": 1.0,
            }

            for index, stage in enumerate(self.stages):

                word_count = len(
                    stage.get(
                        "description", ""
                    ).split()
                )

                timings[f"reveal_{index}"] = 0.6

                timings[f"hold_{index}"] = max(
                    2.5,
                    word_count / 3.0,
                    self.duration / total_stages,
                )

                timings[f"exit_{index}"] = 0.4

        # ==========================================
        # 3. Responsive text helper
        # ==========================================

        def create_readable_text(
            content,
            font_size,
            max_width,
            max_height,
            wrap_width,
            color=WHITE,
        ):

            wrapped = textwrap.fill(
                str(content),
                width=wrap_width,
                break_long_words=True,
                break_on_hyphens=False,
            )

            mob = Text(
                wrapped,
                font_size=font_size,
                color=color,
                line_spacing=0.8,
            )

            if mob.width > max_width:
                mob.scale_to_fit_width(max_width)

            if mob.height > max_height:
                mob.scale_to_fit_height(max_height)

            return mob

        # ==========================================
        # 4. Main title
        # ==========================================

        title = create_readable_text(
            self.title,
            font_size=36,
            max_width=frame_width * 0.85,
            max_height=frame_height * 0.12,
            wrap_width=24 if portrait else 48,
            color=BLUE,
        )

        title.to_edge(
            UP,
            buff=frame_height * 0.05,
        )

        # ==========================================
        # 5. Progress indicator
        # ==========================================

        progress_width = frame_width * 0.82

        segment_width = (
            progress_width / total_stages
        ) * 0.85

        progress_bars = VGroup()

        for index in range(total_stages):

            segment = Rectangle(
                width=segment_width,
                height=0.10,
                stroke_width=0,
                fill_color=GREY,
                fill_opacity=0.5,
            )

            progress_bars.add(segment)

        progress_bars.arrange(
            direction=[1, 0, 0],
            buff=(
                progress_width / total_stages
            ) * 0.15,
        )

        progress_bars.to_edge(
            DOWN,
            buff=frame_height * 0.10,
        )

        scene.play(
            FadeIn(title),
            FadeIn(progress_bars),
            run_time=timings["title"],
        )

        # ==========================================
        # 6. Display each process stage
        # ==========================================

        for index, stage in enumerate(self.stages):

            stage_number = create_readable_text(
                f"Stage {index + 1} of {total_stages}",
                font_size=26,
                max_width=card_width,
                max_height=0.5,
                wrap_width=30,
                color=YELLOW,
            )

            stage_number.move_to([
                0,
                frame_height * 0.24,
                0,
            ])

            card = RoundedRectangle(
                width=card_width,
                height=card_height,
                corner_radius=0.20,
                stroke_color=BLUE,
                stroke_width=3,
                fill_color=BLUE,
                fill_opacity=0.20,
            )

            card.move_to([
                0,
                frame_height * 0.04,
                0,
            ])

            label = create_readable_text(
                stage["label"],
                font_size=42,
                max_width=card_width * 0.85,
                max_height=card_height * 0.75,
                wrap_width=18 if portrait else 30,
                color=WHITE,
            )

            label.move_to(card.get_center())

            stage_box = VGroup(
                card,
                label,
            )

            stage_group = VGroup(
                stage_number,
                stage_box,
            )

            description_text = stage.get(
                "description", ""
            )

            if (
                self.show_descriptions
                and description_text.strip()
            ):

                description = create_readable_text(
                    description_text,
                    font_size=30,
                    max_width=frame_width * 0.82,
                    max_height=frame_height * 0.20,
                    wrap_width=25 if portrait else 55,
                    color=WHITE,
                )

                description.move_to([
                    0,
                    -frame_height * 0.22,
                    0,
                ])

                stage_group.add(description)

            # Reveal the stage and update progress
            # simultaneously instead of separately.

            animations = [
                FadeIn(
                    stage_group,
                    shift=UP * 0.12,
                )
            ]

            if self.animate_flow:

                animations.append(
                    progress_bars[index]
                    .animate.set_fill(
                        GREEN,
                        opacity=1,
                    )
                )

            else:

                progress_bars[index].set_fill(
                    GREEN,
                    opacity=1,
                )

            scene.play(
                *animations,
                run_time=timings[f"reveal_{index}"],
            )

            # Reading duration is now controlled
            # by the allocated scene budget.

            scene.wait(
                timings[f"hold_{index}"]
            )

            scene.play(
                FadeOut(
                    stage_group,
                    shift=DOWN * 0.10,
                ),
                run_time=timings[f"exit_{index}"],
            )

        # ==========================================
        # 7. Process completion
        # ==========================================

        completion = create_readable_text(
            "Process Completed",
            font_size=36,
            max_width=frame_width * 0.82,
            max_height=frame_height * 0.20,
            wrap_width=24,
            color=GREEN,
        )

        scene.play(
            FadeIn(completion),
            run_time=timings["completion"],
        )

        scene.wait(
            timings["final_hold"]
        )

        return {
            "title": title,
            "progress_bars": progress_bars,
            "completion": completion,
            "metadata": self.get_metadata(),
        }
