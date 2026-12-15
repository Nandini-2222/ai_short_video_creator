import json

from pathlib import Path

from manim import Scene, config

from stem_engine.action_timeline import (
    build_action_timeline,
)

from animation_engine.multi_action_dna_renderer import (
    render_multi_action_dna,
)


config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30


class DNAActionDemo(Scene):

    def construct(self):

        actions = [

            {
                "action_id": "original_dna",
                "label": "Original DNA",
                "duration_seconds": 3.27,
            },

            {
                "action_id": "separation",
                "label": "Strand separation",
                "duration_seconds": 4.13,
            },

            {
                "action_id": "pairing",
                "label": "Complementary pairing",
                "duration_seconds": 3.81,
            },

            {
                "action_id": "daughter_molecules",
                "label": "Daughter molecules",
                "duration_seconds": 4.29,
            },
        ]

        timeline = build_action_timeline(
            actions,
            fps=30,
        )

        report = render_multi_action_dna(
            self,
            timeline,
            sequence="ATCGAT",
        )

        report["timeline"] = timeline

        output = (
            Path.home()
            / "stem_runs"
            / "dna"
            / "reports"
        )

        output.mkdir(
            parents=True,
            exist_ok=True,
        )

        path = output / "dna_action_report.json"

        path.write_text(
            json.dumps(
                report,
                indent=2,
            ),
            encoding="utf-8",
        )

        print("\n===== DNA ACTION REPORT =====")

        print(json.dumps(report, indent=2))

        print("Report saved:", path)
