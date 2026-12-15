"""
Reusable Graph Animation Component.

Supports data-driven graph animations for mathematics,
science, engineering, AI/ML and educational topics.
"""

import numpy as np
import textwrap
from manim import config

from manim import (
    Axes,
    Text,
    Dot,
    VGroup,
    VMobject,
    Create,
    FadeIn,
    MoveAlongPath,
    linear,
    BLUE,
    YELLOW,
    GREEN,
    RED,
    WHITE,
    ORANGE,
    PURPLE,
    RIGHT,
    UP,
    DOWN,
)

from .base_component import BaseAnimationComponent


class GraphComponent(BaseAnimationComponent):

    component_type = "graph"

    supported_dimensions = ("2d",)

    COLORS = {
        "blue": BLUE,
        "yellow": YELLOW,
        "green": GREEN,
        "red": RED,
        "white": WHITE,
        "orange": ORANGE,
        "purple": PURPLE,
    }

    # =========================================
    # 1. Validate graph configuration
    # =========================================

    def validate_config(self):

        self.require_fields("points")

        points = self.config["points"]

        if not isinstance(points, (list, tuple)):

            raise TypeError(
                "Graph points must be a list or tuple."
            )

        if len(points) < 2:

            raise ValueError(
                "At least two graph points are required."
            )

        validated_points = []

        for index, point in enumerate(points):

            if not isinstance(point, (list, tuple)):

                raise TypeError(
                    f"Point {index} must be a list or tuple."
                )

            if len(point) != 2:

                raise ValueError(
                    f"Point {index} must contain x and y."
                )

            x = self.validate_number(
                f"Point {index} x",
                point[0],
            )

            y = self.validate_number(
                f"Point {index} y",
                point[1],
            )

            validated_points.append([
                float(x),
                float(y),
            ])

        self.points = np.array(
            validated_points,
            dtype=float,
        )

        # Validate graph labels

        self.title = self.config.get(
            "title",
            "Educational Graph",
        )

        self.x_label = self.config.get(
            "x_label",
            "X",
        )

        self.y_label = self.config.get(
            "y_label",
            "Y",
        )

        for name, value in (
            ("title", self.title),
            ("x_label", self.x_label),
            ("y_label", self.y_label),
        ):

            if not isinstance(value, str):

                raise TypeError(
                    f"{name} must be a string."
                )

        # Validate graph color

        self.color_name = self.config.get(
            "color",
            "blue",
        )

        if self.color_name not in self.COLORS:

            raise ValueError(
                f"Unsupported color: {self.color_name}"
            )

        self.color = self.COLORS[self.color_name]

        # Validate graph display settings

        self.show_points = self.config.get(
            "show_points",
            False,
        )

        self.animate_marker = self.config.get(
            "animate_marker",
            True,
        )

        for name, value in (
            ("show_points", self.show_points),
            ("animate_marker", self.animate_marker),
        ):

            if not isinstance(value, bool):

                raise TypeError(
                    f"{name} must be True or False."
                )

        # Validate graph dimensions

        self.x_length = self.validate_number(
            "x_length",
            self.config.get("x_length", 9),
            minimum=1,
            maximum=12,
        )

        self.y_length = self.validate_number(
            "y_length",
            self.config.get("y_length", 4.5),
            minimum=1,
            maximum=5.5,
        )

        # Validate graph duration

        self.duration = self.get_duration()

        # Calculate or validate axis ranges

        self.x_range = self.validate_axis_range(
            "x_range",
            self.config.get("x_range"),
            self.points[:, 0],
        )

        self.y_range = self.validate_axis_range(
            "y_range",
            self.config.get("y_range"),
            self.points[:, 1],
        )

        return True

    # =========================================
    # 2. Calculate automatic axis ranges
    # =========================================

    def calculate_axis_range(self, values):

        minimum = float(np.min(values))

        maximum = float(np.max(values))

        span = maximum - minimum

        if span == 0:

            padding = max(
                abs(minimum) * 0.1,
                1.0,
            )

        else:

            padding = span * 0.1

        lower = minimum - padding

        upper = maximum + padding

        step = (upper - lower) / 5

        return [
            lower,
            upper,
            step,
        ]

    # =========================================
    # 3. Validate axis ranges
    # =========================================

    def validate_axis_range(
        self,
        name,
        axis_range,
        values,
    ):

        if axis_range is None:

            return self.calculate_axis_range(
                values
            )

        if not isinstance(
            axis_range,
            (list, tuple),
        ):

            raise TypeError(
                f"{name} must be a list or tuple."
            )

        if len(axis_range) != 3:

            raise ValueError(
                f"{name} must contain "
                "minimum, maximum and step."
            )

        lower = self.validate_number(
            f"{name} minimum",
            axis_range[0],
        )

        upper = self.validate_number(
            f"{name} maximum",
            axis_range[1],
        )

        step = self.validate_number(
            f"{name} step",
            axis_range[2],
            minimum=0.000001,
        )

        if lower >= upper:

            raise ValueError(
                f"{name} minimum must be "
                "less than maximum."
            )

        if (
            np.min(values) < lower
            or np.max(values) > upper
        ):

            raise ValueError(
                f"{name} does not contain "
                "all graph points."
            )

        if (upper - lower) / step > 100:

            raise ValueError(
                f"{name} contains too many ticks."
            )

        return [
            lower,
            upper,
            step,
        ]

    # =========================================
    # 4. Create graph axes
    # =========================================

    def create_axes(self):

        axes = Axes(
            x_range=self.x_range,
            y_range=self.y_range,
            x_length=self.x_length,
            y_length=self.y_length,
            tips=False,
            axis_config={
                "include_numbers": False,
            },
        ).shift(DOWN * 0.4)

        x_label = Text(
            self.x_label,
            font_size=22,
        ).next_to(
            axes.x_axis,
            RIGHT,
            buff=0.15,
        )

        y_label = Text(
            self.y_label,
            font_size=22,
        ).next_to(
            axes.y_axis,
            UP,
            buff=0.15,
        )

        return axes, x_label, y_label

    # =========================================
    # 5. Create graph from data points
    # =========================================

    def create_graph(self, axes):

        coordinates = [
            axes.c2p(x, y)
            for x, y in self.points
        ]

        graph = VMobject(
            color=self.color,
            stroke_width=3,
        )

        graph.set_points_as_corners(
            coordinates
        )

        return graph

    # =========================================
    # 6. Create visible data points
    # =========================================

    def create_data_points(self, axes):

        dots = VGroup()

        for x, y in self.points:

            dot = Dot(
                axes.c2p(x, y),
                radius=0.045,
                color=YELLOW,
            )

            dots.add(dot)

        return dots

    # =========================================
    # 7. Render graph animation
    # =========================================

    
    def render(self, scene):

        # Detect portrait or landscape canvas.
        portrait = config.frame_height > config.frame_width

        safe_width = config.frame_width * 0.84

        # Responsive graph title.
        title_text = textwrap.fill(
            self.title,
            width=24 if portrait else 60,
        )

        title = Text(
            title_text,
            font_size=30 if portrait else 34,
        )

        if title.width > safe_width:
            title.scale_to_fit_width(safe_width)

        title.to_edge(UP, buff=0.4)

        # Create graph axes.
        axes, x_label, y_label = self.create_axes()

        if portrait:

            # Place the horizontal label below the graph.
            x_label.next_to(
                axes.x_axis,
                DOWN,
                buff=0.3,
            )

            y_label.next_to(
                axes.y_axis,
                UP,
                buff=0.2,
            )

        # Fit the complete graph layout.
        layout = VGroup(
            axes,
            x_label,
            y_label,
        )

        if layout.width > safe_width:
            layout.scale_to_fit_width(safe_width)

        if portrait:

            available_height = min(
                4.8,
                title.get_bottom()[1]
                + config.frame_height / 2
                - 0.8,
            )

            if layout.height > available_height:
                layout.scale_to_fit_height(
                    available_height
                )

            layout.move_to(DOWN * 0.45)

            if layout.get_top()[1] > title.get_bottom()[1] - 0.25:

                layout.shift(
                    DOWN * (
                        layout.get_top()[1]
                        - title.get_bottom()[1]
                        + 0.25
                    )
                )

        # Generate graph after resizing the axes.
        graph = self.create_graph(axes)

        data_points = None
        marker = None

        # Preserve the original duration behavior
        # unless a complete timing budget is supplied.
        budget = self.config.get(
            "total_duration"
        )

        if budget is not None:

            budget = float(budget)

            if not np.isfinite(budget) or budget <= 0:
                raise ValueError(
                    "Invalid graph timing budget."
                )

            weights = {
                "title": 0.5,
                "axes": 1.0,
                "graph": 1.5,
                "movement": 2.0,
            }

            if self.show_points:
                weights["points"] = 0.5

            if self.animate_marker:
                weights["marker"] = 0.5

            total_weight = sum(
                weights.values()
            )

            # Reserve two frames for rounding.
            usable_time = (
                budget - 2 / config.frame_rate
            )

            minimum_time = (
                len(weights) / config.frame_rate
            )

            if usable_time < minimum_time:
                raise ValueError(
                    "Graph timing budget is too short."
                )

            remaining_time = (
                usable_time - minimum_time
            )

            timings = {
                name: (
                    1 / config.frame_rate
                    + remaining_time
                    * weight / total_weight
                )
                for name, weight in weights.items()
            }

        else:

            timings = {
                "title": 0.5,
                "axes": 1.0,
                "graph": 1.5,
                "points": 0.5,
                "marker": 0.5,
                "movement": self.duration,
            }

        # Display the title.
        scene.play(
            FadeIn(title),
            run_time=timings["title"],
        )

        # Display axes and labels.
        scene.play(
            Create(axes),
            FadeIn(x_label),
            FadeIn(y_label),
            run_time=timings["axes"],
        )

        # Draw the graph.
        scene.play(
            Create(graph),
            run_time=timings["graph"],
        )

        # Display calculated data points.
        if self.show_points:

            data_points = self.create_data_points(
                axes
            )

            scene.play(
                FadeIn(data_points),
                run_time=timings["points"],
            )

        # Animate movement along the graph.
        if self.animate_marker:

            marker = Dot(
                graph.get_start(),
                radius=0.09 if portrait else 0.12,
                color=YELLOW,
            )

            scene.play(
                FadeIn(marker),
                run_time=timings["marker"],
            )

            scene.play(
                MoveAlongPath(marker, graph),
                run_time=timings["movement"],
                rate_func=linear,
            )

        else:

            scene.wait(
                timings["movement"]
            )

        return {
            "title": title,
            "axes": axes,
            "graph": graph,
            "data_points": data_points,
            "marker": marker,
            "metadata": self.get_metadata(),
        }



    # =========================================
    # 8. Return graph metadata
    # =========================================

    def get_metadata(self):

        metadata = super().get_metadata()

        metadata.update({

            "title": self.title,

            "x_label": self.x_label,

            "y_label": self.y_label,

            "x_range": self.x_range,

            "y_range": self.y_range,

            "color": self.color_name,

            "point_count": len(self.points),

            "show_points": self.show_points,

            "animate_marker": self.animate_marker,

            "start_point": (
                self.points[0].tolist()
            ),

            "end_point": (
                self.points[-1].tolist()
            ),

        })

        return metadata