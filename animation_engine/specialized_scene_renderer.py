
"""
Unified specialized educational scene renderer.

Uses existing scientific animation engines
without additional AI calls or topic classification.
"""

import json
import math
import os

from pathlib import Path

from animation_engine import renderer
from manim import *

from animation_engine.supporting_scene_renderer import (
    SupportingSceneRenderer,
)

from animation_engine.educational_scene_renderer import (
    EducationalSceneRenderer,
)

from animation_engine.animation_router import (
    load_specialized_renderer,
)

from stem_engine.unified_scene_adapter import (
    validate_specialized_instruction,
)


MINIMUM_DURATIONS = {
    "physics": 1.0,
    "molecular_structure": 4.0,
    "chemical_interaction": 8.0,
    "machine_learning": 8.0,
    "engineering": 8.0,
    "stem_3d": 8.0,
}


PHYSICS_MODELS = {
    "free_fall": "free_fall",
    "projectile_motion": "projectile",
    "circular_motion": "circular",
    "pendulum": "pendulum",
}


PHYSICS_PARAMETERS = {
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


EXPECTED_STATUS = {
    "physics": "physics_render_completed",
    "molecular_structure": "molecule_render_completed",
    "chemical_interaction": "chemical_interaction_completed",
    "machine_learning": "ml_render_completed",
    "engineering": "engineering_render_completed",
    "stem_3d": "stem_3d_render_completed",
}


def load_scene_data():

    package_path = os.environ.get(
        "EDUCATIONAL_SCENE_FILE"
    )

    if not package_path:
        raise ValueError(
            "Missing educational scene file."
        )

    package = json.loads(
        Path(package_path).read_text(
            encoding="utf-8"
        )
    )

    if package.get("status") != "voice_ready":
        raise ValueError(
            "Voice-ready package required."
        )

    number = int(
        os.environ.get(
            "EDUCATIONAL_SCENE_NUMBER", "1"
        )
    )

    if number not in range(1, 7):
        raise ValueError("Invalid scene number.")

    scene = package["scenes"][number - 1]

    instruction = scene["animation_instruction"]

    validate_specialized_instruction(instruction)

    duration = float(scene["duration_seconds"])

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid scene duration.")

    return package, number, scene, instruction, duration


def execute_specialized_animation(
    scene,
    rendering,
    narration_duration,
):

    engine = rendering["engine"]
    model = rendering["model"]
    dimension = rendering["dimension"]

    if engine not in MINIMUM_DURATIONS:
        raise ValueError(
            f"Unsupported engine: {engine}"
        )

    if dimension != (
        "3d" if engine == "stem_3d" else "2d"
    ):
        raise ValueError(
            "Engine and dimension mismatch."
        )

    # Use a safe animation duration.
    # The automatic renderer will normalize
    # the final MP4 to the narration duration.

    playback_duration = max(
        narration_duration,
        12.0,
    )

    print(
        "[SPECIALIZED RENDERER] Engine:",
        engine,
    )

    print(
        "[SPECIALIZED RENDERER] Model:",
        model,
    )

    print(
        "[SPECIALIZED RENDERER] Dimension:",
        dimension,
    )

    print(
        "[SPECIALIZED RENDERER] Narration duration:",
        narration_duration,
    )

    print(
        "[SPECIALIZED RENDERER] Playback duration:",
        playback_duration,
    )

    if engine == "stem_3d":

        from animation_engine.visual_objects.stem_3d_renderer import (
            render_stem_3d,
        )

        if not isinstance(scene, ThreeDScene):
            raise TypeError(
                "3D animation requires ThreeDScene."
            )

        report = render_stem_3d(
            scene,
            model,
            playback_duration=playback_duration,
        )

    else:

        route = {
            "route_type": "specialized",
            "engine": engine,
            "model": model,
        }

        renderer = load_specialized_renderer(route)

        if engine == "physics":

            renderer_model = PHYSICS_MODELS[model]

            report = renderer(
                scene=scene,
                model=renderer_model,
                parameters=PHYSICS_PARAMETERS[
                    renderer_model
                ].copy(),
                playback_duration=playback_duration,
            )

        else:

            report = renderer(
                scene,
                model,
                playback_duration=playback_duration,
            )

    if report.get("status") != EXPECTED_STATUS[engine]:
        raise RuntimeError(
            f"Specialized rendering failed: {report}"
        )

    print(
        "[SPECIALIZED RENDERER] SUCCESS:",
        report["status"],
    )

    return report



class SpecializedEducationalSceneRenderer(
    EducationalSceneRenderer
):

    def construct(self):

        (
            self.package,
            self.scene_number,
            self.scene_data,
            self.specification,
            self.target_duration,
        ) = load_scene_data()

        self.scene_config = (
            self.specification["config"]
        )

        if self.specification["dimension"] != "2d":
            raise ValueError(
                "This renderer supports 2D scenes only."
            )

        render_type = self.specification["render_type"]

        methods = {
            "animated_title":
                self.render_supporting_scene,

            "element_highlighting":
                self.render_supporting_scene,

            "specialized_animation":
                self.render_specialized_mechanism,

            "model_explanation":
                self.render_supporting_scene,

            "result_visualization":
                self.render_supporting_scene,

            "animated_summary":
                self.render_supporting_scene,
        }

        methods[render_type]()

        remaining = (
            self.target_duration
            - self.renderer.time
        )

        if remaining > 1 / config.frame_rate:
            self.wait(remaining)

        print(
            "[SPECIALIZED RENDERER] Scene completed:",
            self.scene_number,
        )

    def render_supporting_scene(self):

        renderer = SupportingSceneRenderer(
            self
        )

        renderer.render()

    def render_specialized_introduction(self):

        self.create_header(
            self.package["topic"]
        )

        self.show_cards(
            self.scene_config["lines"],
            color=BLUE,
            font_size=30,
        )

    def render_specialized_mechanism(self):

        execute_specialized_animation(
            scene=self,
            rendering=self.scene_config[
                "specialized_rendering"
            ],
            narration_duration=self.target_duration,
        )


class SpecializedEducational3DRenderer(ThreeDScene):

    def construct(self):

        (
            package,
            number,
            scene,
            instruction,
            duration,
        ) = load_scene_data()

        if number != 3:
            raise ValueError(
                "Only mechanism scenes currently use 3D."
            )

        if instruction["dimension"] != "3d":
            raise ValueError(
                "A 3D instruction is required."
            )

        execute_specialized_animation(
            scene=self,
            rendering=instruction["config"][
                "specialized_rendering"
            ],
            narration_duration=duration,
        )

        print(
            "[SPECIALIZED 3D RENDERER] Scene completed."
        )
