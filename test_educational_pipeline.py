
import json
import unittest
import tempfile

from pathlib import Path
from unittest.mock import patch

from stem_engine.educational_pipeline import (
    generate_complete_educational_video,
    validate_pipeline_inputs,
    require_status,
)


MODULE = "stem_engine.educational_pipeline"


class TestEducationalPipeline(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.output_dir = Path(self.temp.name)

    def test_valid_inputs(self):

        self.assertTrue(
            validate_pipeline_inputs(
                "Free Fall",
                "beginner",
                "2d",
                720,
                1280,
                30,
            )
        )

    def test_empty_topic(self):

        with self.assertRaises(ValueError):

            validate_pipeline_inputs(
                "",
                "beginner",
                "2d",
                720,
                1280,
                30,
            )

    def test_invalid_level(self):

        with self.assertRaises(ValueError):

            validate_pipeline_inputs(
                "Free Fall",
                "expert",
                "2d",
                720,
                1280,
                30,
            )

    def test_unsupported_3d(self):

        with self.assertRaises(
            NotImplementedError
        ):

            validate_pipeline_inputs(
                "Free Fall",
                "beginner",
                "3d",
                720,
                1280,
                30,
            )

    def test_invalid_resolution(self):

        with self.assertRaises(ValueError):

            validate_pipeline_inputs(
                "Free Fall",
                "beginner",
                "2d",
                1280,
                720,
                30,
            )

    def test_invalid_fps(self):

        with self.assertRaises(ValueError):

            validate_pipeline_inputs(
                "Free Fall",
                "beginner",
                "2d",
                720,
                1280,
                15,
            )

    def test_successful_status(self):

        result = {"status": "success"}

        self.assertEqual(
            require_status(
                result,
                "success",
                "test",
            ),
            result,
        )

    def test_failed_status(self):

        with self.assertRaises(RuntimeError):

            require_status(
                {"status": "failed"},
                "success",
                "test",
            )

    def test_invalid_stage_result(self):

        with self.assertRaises(RuntimeError):

            require_status(
                None,
                "success",
                "test",
            )

    def test_complete_pipeline(self):

        progress_updates = []

        with (
            patch(
                MODULE + ".generate_hybrid_instruction"
            ) as hybrid,

            patch(
                MODULE + ".generate_scene_content"
            ) as content,

            patch(
                MODULE + ".build_scene_instructions"
            ) as instructions,

            patch(
                MODULE + ".generate_educational_voice"
            ) as voice,

            patch(
                MODULE + ".render_all_educational_scenes"
            ) as render,

            patch(
                MODULE + ".assemble_educational_video"
            ) as assembly,
        ):

            hybrid.return_value = {
                "status": "success",
                "topic": "Free Fall",
                "subject": "Physics",
                "component_type": "motion",
                "generation_route": "deterministic",
            }

            content.return_value = {
                "status": "content_ready",
            }

            instructions.return_value = {
                "status": "instructions_ready",
            }

            voice.return_value = {
                "status": "voice_ready",
                "actual_duration": 56.77,
                "target_duration": 60,
            }

            render.return_value = {
                "status": "rendering_completed",
                "educational_package": voice.return_value,
                "visual_paths": [
                    f"scene_{i}.mp4"
                    for i in range(1, 7)
                ],
                "manifest_path": "render_manifest.json",
            }

            assembly.return_value = {
                "status": "video_ready",
                "final_video": {
                    "path": "final_video.mp4",
                    "duration_seconds": 56.7,
                    "has_audio": True,
                },
                "manifest_path": "final_manifest.json",
            }

            result = generate_complete_educational_video(
                topic="Free Fall",
                output_dir=self.output_dir,
                progress_callback=progress_updates.append,
            )

            self.assertEqual(
                result["status"],
                "success",
            )

            self.assertEqual(
                len(result["stages"]),
                6,
            )

            self.assertEqual(
                len(result["checkpoints"]),
                6,
            )

            self.assertEqual(
                result["generation_route"],
                "deterministic",
            )

            self.assertEqual(
                result["final_video_path"],
                "final_video.mp4",
            )

            self.assertTrue(
                result["has_audio"]
            )

            self.assertFalse(
                result["factual_accuracy_verified"]
            )

            self.assertEqual(
                progress_updates[-1]["progress"],
                100,
            )

            for mock in (
                hybrid,
                content,
                instructions,
                voice,
                render,
                assembly,
            ):

                mock.assert_called_once()

            content.assert_called_once_with(
                hybrid.return_value
            )

            instructions.assert_called_once_with(
                content.return_value
            )

            voice.assert_called_once_with(
                instructions.return_value
            )

            self.assertEqual(
                render.call_args.kwargs[
                    "educational_package"
                ],
                voice.return_value,
            )

            self.assertTrue(
                Path(result["report_path"]).is_file()
            )

            saved = json.loads(
                Path(
                    result["report_path"]
                ).read_text(encoding="utf-8")
            )

            self.assertEqual(
                saved["status"],
                "success",
            )

    @patch(
        MODULE + ".generate_scene_content"
    )
    @patch(
        MODULE + ".generate_hybrid_instruction"
    )
    def test_stop_on_hybrid_failure(
        self,
        hybrid,
        content,
    ):

        hybrid.return_value = {
            "status": "unsupported_topic",
            "message": "Unsupported concept.",
        }

        result = generate_complete_educational_video(
            topic="Unsupported Concept",
            output_dir=self.output_dir,
        )

        self.assertEqual(
            result["status"],
            "failed",
        )

        self.assertEqual(
            result["failed_stage"],
            "hybrid_generation",
        )

        content.assert_not_called()

        self.assertTrue(
            Path(result["error_log"]).is_file()
        )

    @patch(
        MODULE + ".build_scene_instructions"
    )
    @patch(
        MODULE + ".generate_scene_content"
    )
    @patch(
        MODULE + ".generate_hybrid_instruction"
    )
    def test_stop_on_content_failure(
        self,
        hybrid,
        content,
        instructions,
    ):

        hybrid.return_value = {
            "status": "success",
        }

        content.side_effect = RuntimeError(
            "Simulated content failure."
        )

        result = generate_complete_educational_video(
            topic="Free Fall",
            output_dir=self.output_dir,
        )

        self.assertEqual(
            result["status"],
            "failed",
        )

        self.assertEqual(
            result["failed_stage"],
            "scene_content_generation",
        )

        instructions.assert_not_called()


if __name__ == "__main__":

    unittest.main(verbosity=2)
