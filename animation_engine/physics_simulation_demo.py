
import os

from manim import *

from animation_engine.visual_objects.physics_renderer import (
    render_physics_simulation,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30
config.background_color = "#101827"


MODEL_PARAMETERS = {

    "free_fall": {
        "initial_height": 10,
        "initial_velocity": 0,
        "gravity": 9.81,
        "fps": 30,
    },

    "projectile": {
        "speed": 10,
        "angle_degrees": 45,
        "gravity": 9.81,
    },

    "circular": {
        "radius": 2,
        "angular_speed": 1,
        "duration": 6,
    },

    "pendulum": {
        "length": 2,
        "angle_degrees": 10,
        "gravity": 9.81,
        "duration": 6,
    },

}


class PhysicsSimulationDemo(Scene):

    def construct(self):

        model = os.environ.get(
            "PHYSICS_MODEL",
            "free_fall",
        )

        if model not in MODEL_PARAMETERS:

            raise ValueError(
                f"Unsupported model: {model}"
            )

        report = render_physics_simulation(
            scene=self,
            model=model,
            parameters=MODEL_PARAMETERS[model],
            playback_duration=8.0,
        )

        print(
            "\nDEMO STATUS:",
            report["status"],
        )
