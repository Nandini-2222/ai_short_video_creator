"""
Reusable Motion Animation Component.

Animates objects using coordinate-based trajectories
provided by scientific simulations or educational
animation instructions.
"""

import numpy as np

from manim import (
    Dot,
    Circle,
    Square,
    Triangle,
    VMobject,
    FadeIn,
    Create,
    ValueTracker,
    linear,
    YELLOW,
    BLUE,
    GREEN,
    RED,
    WHITE,
    ORANGE,
    PURPLE,
)

from .base_component import BaseAnimationComponent


class MotionComponent(BaseAnimationComponent):

    component_type = "motion"

    supported_dimensions = ("2d",)

    COLORS = {
        "yellow": YELLOW,
        "blue": BLUE,
        "green": GREEN,
        "red": RED,
        "white": WHITE,
        "orange": ORANGE,
        "purple": PURPLE,
    }

    SUPPORTED_OBJECTS = (
        "dot",
        "circle",
        "square",
        "triangle",
    )

    # -----------------------------------------
    # 1. Validate motion configuration
    # -----------------------------------------

    def validate_config(self):

        self.require_fields("points")

        points = self.config["points"]

        if not isinstance(points, (list, tuple)):

            raise TypeError(
                "Motion points must be a list or tuple."
            )

        if len(points) < 2:

            raise ValueError(
                "At least two motion points are required."
            )

        normalized_points = []

        for index, point in enumerate(points):

            if not isinstance(point, (list, tuple)):

                raise TypeError(
                    f"Point {index} must be a list or tuple."
                )

            if len(point) != 2:

                raise ValueError(
                    f"Point {index} must contain x and y coordinates."
                )

            x = self.validate_number(
                f"Point {index} x",
                point[0],
            )

            y = self.validate_number(
                f"Point {index} y",
                point[1],
            )

            normalized_points.append(
                [float(x), float(y), 0.0]
            )

        self.points = np.array(
            normalized_points,
            dtype=float,
        )

        # Validate object type

        self.object_type = self.config.get(
            "object_type",
            "dot",
        )

        if self.object_type not in self.SUPPORTED_OBJECTS:

            raise ValueError(
                f"Unsupported object type: {self.object_type}"
            )

        # Validate object color

        self.color_name = self.config.get(
            "color",
            "yellow",
        )

        if self.color_name not in self.COLORS:

            raise ValueError(
                f"Unsupported color: {self.color_name}"
            )

        self.color = self.COLORS[self.color_name]

        # Validate object size

        self.object_size = self.validate_number(
            "object_size",
            self.config.get("object_size", 0.25),
            minimum=0.01,
            maximum=2.0,
        )

        # Validate path visibility

        self.show_path = self.config.get(
            "show_path",
            True,
        )

        if not isinstance(self.show_path, bool):

            raise TypeError(
                "show_path must be True or False."
            )

        # Validate animation duration

        self.duration = self.get_duration()

        # Optional physical timestamps

        timestamps = self.config.get("timestamps")

        if timestamps is None:

            self.timestamps = np.linspace(
                0.0,
                1.0,
                len(self.points),
            )

        else:

            if not isinstance(timestamps, (list, tuple)):

                raise TypeError(
                    "timestamps must be a list or tuple."
                )

            if len(timestamps) != len(self.points):

                raise ValueError(
                    "Each point must have one timestamp."
                )

            validated_times = [
                self.validate_number(
                    f"Timestamp {index}",
                    value,
                )
                for index, value in enumerate(timestamps)
            ]

            times = np.array(
                validated_times,
                dtype=float,
            )

            if np.any(np.diff(times) <= 0):

                raise ValueError(
                    "Timestamps must be strictly increasing."
                )

            self.timestamps = (
                (times - times[0])
                / (times[-1] - times[0])
            )

        return True

    # -----------------------------------------
    # 2. Create animation object
    # -----------------------------------------

    def create_object(self):

        if self.object_type == "dot":

            obj = Dot(
                radius=self.object_size,
                color=self.color,
            )

        elif self.object_type == "circle":

            obj = Circle(
                radius=self.object_size,
                color=self.color,
                fill_opacity=1,
            )

        elif self.object_type == "square":

            obj = Square(
                side_length=self.object_size * 2,
                color=self.color,
                fill_opacity=1,
            )

        else:

            obj = Triangle(
                color=self.color,
                fill_opacity=1,
            ).scale_to_fit_height(
                self.object_size * 2
            )

        obj.move_to(self.points[0])

        return obj

    # -----------------------------------------
    # 3. Create motion trajectory
    # -----------------------------------------

    def create_path(self):

        path = VMobject(
            color=BLUE,
            stroke_width=2,
        )

        path.set_points_as_corners(
            self.points
        )

        return path

    # -----------------------------------------
    # 4. Calculate interpolated position
    # -----------------------------------------

    def get_position(self, progress):

        progress = self.validate_number(
            "progress",
            progress,
            minimum=0.0,
            maximum=1.0,
        )

        x = np.interp(
            progress,
            self.timestamps,
            self.points[:, 0],
        )

        y = np.interp(
            progress,
            self.timestamps,
            self.points[:, 1],
        )

        return np.array(
            [x, y, 0.0]
        )

    # -----------------------------------------
    # 5. Render motion animation
    # -----------------------------------------

    def render(self, scene):

        obj = self.create_object()

        path = self.create_path()

        tracker = ValueTracker(0.0)

        if self.show_path:

            scene.play(
                Create(path),
                run_time=0.5,
            )

        scene.play(
            FadeIn(obj),
            run_time=0.5,
        )

        def update_object(mob):

            position = self.get_position(
                tracker.get_value()
            )

            mob.move_to(position)

        obj.add_updater(update_object)

        scene.play(
            tracker.animate.set_value(1.0),
            run_time=self.duration,
            rate_func=linear,
        )

        obj.clear_updaters()

        obj.move_to(self.points[-1])

        return {
            "object": obj,
            "path": path if self.show_path else None,
            "metadata": self.get_metadata(),
        }

    # -----------------------------------------
    # 6. Return motion metadata
    # -----------------------------------------

    def get_metadata(self):

        metadata = super().get_metadata()

        metadata.update({
            "object_type": self.object_type,
            "color": self.color_name,
            "object_size": self.object_size,
            "point_count": len(self.points),
            "start_position": self.points[0].tolist(),
            "end_position": self.points[-1].tolist(),
            "show_path": self.show_path,
            "timing_mode": (
                "provided_timestamps"
                if "timestamps" in self.config
                and self.config["timestamps"] is not None
                else "uniform"
            ),
        })

        return metadata