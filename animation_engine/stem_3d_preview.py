
"""
Basic STEM 3D Animation Preview.

Verifies reusable 3D objects, object movement
and camera movement using Manim.
"""

from manim import *
import numpy as np


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30
config.background_color = "#101827"


class STEM3DPreview(ThreeDScene):

    def construct(self):

        # =====================================
        # 1. Configure 3D camera
        # =====================================

        self.set_camera_orientation(
            phi=65 * DEGREES,
            theta=-45 * DEGREES,
            zoom=0.85,
        )

        # =====================================
        # 2. Fixed educational labels
        # =====================================

        title = Text(
            "3D STEM Animation",
            font_size=34,
            color=BLUE,
        ).to_edge(UP, buff=0.35)

        if title.width > 3.8:
            title.scale_to_fit_width(3.8)

        subtitle = Text(
            "Reusable 3D Objects",
            font_size=23,
            color=YELLOW,
        ).next_to(
            title,
            DOWN,
            buff=0.25,
        )

        footer = Text(
            "Manim 3D Rendering Engine",
            font_size=16,
            color=GREY_B,
        ).to_edge(DOWN, buff=0.30)

        self.add_fixed_in_frame_mobjects(
            title,
            subtitle,
            footer,
        )

        # =====================================
        # 3. Create spatial axes
        # =====================================

        axes = ThreeDAxes(
            x_range=[-2, 2, 1],
            y_range=[-2, 2, 1],
            z_range=[-1, 2, 1],
            x_length=3,
            y_length=3,
            z_length=2.25,
            axis_config={
                "color": GREY_B,
                "include_numbers": False,
            },
        )

        # =====================================
        # 4. Create actual 3D objects
        # =====================================

        sphere = Sphere(
            radius=0.36,
            resolution=(12, 24),
        )

        sphere.set_color(BLUE)

        sphere.move_to(
            axes.c2p(-1, 0, 0.5)
        )

        cube = Cube(
            side_length=0.65,
            fill_opacity=0.85,
            fill_color=GREEN,
            stroke_width=1,
        )

        cube.move_to(
            axes.c2p(1, 0, 0.5)
        )

        cylinder = Cylinder(
            radius=0.25,
            height=0.8,
            resolution=(12, 24),
            direction=OUT,
        )

        cylinder.set_color(YELLOW)

        cylinder.move_to(
            axes.c2p(0, 1, 0.5)
        )

        objects = VGroup(
            sphere,
            cube,
            cylinder,
        )

        # =====================================
        # 5. Reveal objects
        # =====================================

        self.play(
            Create(axes),
            FadeIn(objects),
            run_time=2,
        )

        # =====================================
        # 6. Animate object movement
        # =====================================

        self.play(

            sphere.animate.move_to(
                axes.c2p(-1, 0, 1.5)
            ),

            Rotate(
                cube,
                angle=PI,
                axis=OUT,
            ),

            Rotate(
                cylinder,
                angle=PI / 2,
                axis=RIGHT,
            ),

            run_time=3,
        )

        # =====================================
        # 7. Animate camera movement
        # =====================================

        self.move_camera(

            phi=70 * DEGREES,

            theta=45 * DEGREES,

            run_time=3,
        )

        # =====================================
        # 8. Return sphere to initial position
        # =====================================

        self.play(

            sphere.animate.move_to(
                axes.c2p(-1, 0, 0.5)
            ),

            Rotate(
                cube,
                angle=PI / 2,
                axis=UP,
            ),

            run_time=2,
        )

        self.wait(2)

        print("\n" + "=" * 50)
        print("3D RENDERING REPORT")
        print("=" * 50)

        print("3D objects: 3")
        print("Object movement: completed")
        print("Object rotation: completed")
        print("Camera movement: completed")
        print("Rendered duration:", self.renderer.time)
        print("Additional AI calls: 0")
        print("STATUS: 3D_PREVIEW_COMPLETED")
