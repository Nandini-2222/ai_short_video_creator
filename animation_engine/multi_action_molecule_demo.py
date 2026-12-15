import json
from pathlib import Path

from manim import Scene, config

from stem_engine.scientific_action_registry import (
    get_scientific_actions,
)

from stem_engine.action_timeline import (
    build_action_timeline,
)

from animation_engine.multi_action_molecule_renderer import (
    render_multi_action_molecule,
)


config.pixel_width = 720
config.pixel_height = 1280
config.frame_width = 4.5
config.frame_height = 8
config.frame_rate = 30


REPORT_DIR = Path.home() / "stem_runs" / "mol" / "reports"

REPORT_DIR.mkdir(
    parents=True,
    exist_ok=True,
)


def run_model(scene, model):

    print("\n" + "=" * 50)
    print("RENDERING MODEL:", model)
    print("=" * 50)

    actions = get_scientific_actions(
        "molecular_structure",
        model,
    )

    durations = [
        3.27,
        4.13,
        3.81,
        4.29,
    ]

    timeline = build_action_timeline(
        [
            {
                "action_id": action["action_id"],
                "label": action["label"],
                "duration_seconds": duration,
            }
            for action, duration in zip(
                actions,
                durations,
            )
        ],
        fps=30,
    )

    report = render_multi_action_molecule(
        scene,
        model,
        timeline,
    )

    sync = report[
        "action_synchronization_report"
    ]

    assert report["structure_validated"]

    assert sync["action_count"] == 4

    assert sync["movement_count"] == 9

    assert sync["expected_frames"] == 465

    assert sync["actual_frames"] == 465

    assert sync["maximum_boundary_error_frames"] <= 1

    report_path = REPORT_DIR / f"{model}_report.json"

    report_path.write_text(
        json.dumps(
            report,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )

    print("\n[PASS] Molecular structure validated")
    print("[PASS] Four scientific actions rendered")
    print("[PASS] Nine movement windows rendered")
    print("[PASS] Expected and actual frames match")
    print("[PASS] Synchronization tolerance verified")

    print("Report:", report_path)

    print(
        f"STATUS: {model.upper()}_RENDER_PASSED"
    )


class WaterActionDemo(Scene):

    def construct(self):
        run_model(self, "water")


class HydrogenActionDemo(Scene):

    def construct(self):
        run_model(self, "hydrogen")


class OxygenActionDemo(Scene):

    def construct(self):
        run_model(self, "oxygen")


class NitrogenActionDemo(Scene):

    def construct(self):
        run_model(self, "nitrogen")


class CarbonDioxideActionDemo(Scene):

    def construct(self):
        run_model(self, "carbon_dioxide")


class HydrogenChlorideActionDemo(Scene):

    def construct(self):
        run_model(self, "hydrogen_chloride")
