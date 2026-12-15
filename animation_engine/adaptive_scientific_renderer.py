import json
import math
import os

from pathlib import Path

from manim import (
    Scene,
    ThreeDScene,
    Text,
    UP,
    BLUE_B,
    config,
)

from animation_engine.action_scientific_renderer import (
    render_action_kmeans,
)

from animation_engine.multi_action_ml_renderer import (
    render_multi_action_ml,
)

from animation_engine.multi_action_molecule_renderer import (
    render_multi_action_molecule,
)

# DNA_ACTION_INTEGRATION_V1
from animation_engine.multi_action_dna_renderer import (
    render_multi_action_dna,
)

# PHYSICS_ACTION_INTEGRATION_V1
from animation_engine.multi_action_physics_renderer import (
    render_multi_action_physics,
)

from animation_engine.specialized_scene_renderer import (
    execute_specialized_animation,
)

from animation_engine.visual_objects.dna_renderer import (
    render_dna_replication,
)

from stem_engine.adaptive_scene_package import (
    validate_adaptive_scene_package,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30


def load_adaptive_scientific_scene():

    package_path = os.environ.get(
        "EDUCATIONAL_SCENE_FILE"
    )

    if not package_path:
        raise ValueError("Missing scene package.")

    package = json.loads(
        Path(package_path).read_text(
            encoding="utf-8-sig"
        )
    )

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_voice_ready":
        raise ValueError(
            "Adaptive voice-ready package required."
        )

    number = int(
        os.environ.get(
            "EDUCATIONAL_SCENE_NUMBER",
            "1",
        )
    )

    if not 1 <= number <= package["scene_count"]:
        raise ValueError("Invalid scene number.")

    scene = package["scenes"][number - 1]

    route = scene["scientific_route"]

    duration = float(scene["duration_seconds"])

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid scene duration.")

    if not route["scientific_animation"]:
        raise ValueError(
            "Scientific animation route required."
        )

    return package, scene, route, duration


def execute_adaptive_scientific_animation(
    scene,
    package,
    route,
    duration,
    data=None,
):

    data = data or {}

    if data.get("action_narration_ready"):

        key = (
            route.get("engine"),
            route.get("model"),
        )

        supported_action_models = {
            ("machine_learning", "kmeans"),
            ("machine_learning", "neural_network"),
            ("machine_learning", "linear_regression"),
            ("molecular_structure", "carbon_dioxide"),
            ("molecular_structure", "hydrogen"),
            ("molecular_structure", "hydrogen_chloride"),
            ("molecular_structure", "nitrogen"),
            ("molecular_structure", "oxygen"),
            ("molecular_structure", "water"),
            ("biology", "dna_replication"),
            ("physics", "circular_motion"),
            ("physics", "free_fall"),
            ("physics", "pendulum"),
            ("physics", "projectile_motion"),
        }

        if (
            key not in supported_action_models
            or route["selected_dimension"] != "2d"
        ):
            raise ValueError(
                "Action renderer unavailable for this route."
            )

        timeline = data["action_timeline"]

        if key == ("machine_learning", "kmeans"):

            report = render_action_kmeans(
                scene,
                timeline,
            )

        elif key == ("biology", "dna_replication"):

            report = render_multi_action_dna(
                scene,
                timeline,
                sequence="ATCGAT",
            )


        elif key[0] == "physics":

            report = render_multi_action_physics(
                scene,
                key[1],
                timeline,
            )

        elif key[0] == "molecular_structure":

            report = render_multi_action_molecule(
                scene,
                key[1],
                timeline,
            )

        else:

            report = render_multi_action_ml(
                scene,
                key[1],
                timeline,
            )

        sync_report = report[
            "action_synchronization_report"
        ]

        report_path = Path(
            os.environ["EDUCATIONAL_ACTION_REPORT"]
        )

        report_path.write_text(
            json.dumps(sync_report, indent=2),
            encoding="utf-8",
        )

        print("[ACTION REPORT]", report_path)

        return

    route_type = route["route_type"]

    if route_type == "scientific_2d":

        if route["model"] != "dna_replication":
            raise NotImplementedError(
                route["model"]
            )

        title = Text(
            package["topic"],
            font_size=36,
            color=BLUE_B,
        )

        if title.width > config.frame_width * 0.88:

            title.scale_to_fit_width(
                config.frame_width * 0.88
            )

        title.to_edge(UP, buff=0.5)

        scene.add(title)

        report = render_dna_replication(
            scene=scene,
            sequence="ATCGAT",
            playback_duration=duration,
        )

    elif route_type in (
        "specialized_2d",
        "specialized_3d",
    ):

        report = execute_specialized_animation(
            scene=scene,
            rendering={
                "engine": route["engine"],
                "model": route["model"],
                "dimension": route["selected_dimension"],
            },
            narration_duration=duration,
        )

    else:

        raise ValueError(
            f"Unsupported scientific route: {route_type}"
        )

    remaining = duration - scene.renderer.time

    if remaining >= 1 / config.frame_rate:
        scene.wait(remaining)

    print(
        "[SCIENTIFIC RENDER] Result:",
        report,
    )

    print(
        "[SCIENTIFIC RENDER] Target duration:",
        duration,
    )

    print(
        "[SCIENTIFIC RENDER] Actual duration:",
        scene.renderer.time,
    )


class AdaptiveScientific2DRenderer(Scene):

    def construct(self):

        package, data, route, duration = (
            load_adaptive_scientific_scene()
        )

        if route["selected_dimension"] != "2d":
            raise ValueError("2D route required.")

        execute_adaptive_scientific_animation(
            self,
            package,
            route,
            duration,
            data=data,
        )


class AdaptiveScientific3DRenderer(ThreeDScene):

    def construct(self):

        package, data, route, duration = (
            load_adaptive_scientific_scene()
        )

        if route["selected_dimension"] != "3d":
            raise ValueError("3D route required.")

        execute_adaptive_scientific_animation(
            self,
            package,
            route,
            duration,
            data=data,
        )