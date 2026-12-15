
import json
import unittest
import tempfile

from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

from stem_engine.automatic_scene_renderer import (
    create_safe_name,
    build_render_command,
    find_rendered_video,
    render_single_scene,
    render_all_educational_scenes,
)


class TestAutomaticSceneRenderer(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(
            self.temp.cleanup
        )

        self.directory = Path(
            self.temp.name
        )

        source = Path(
            "outputs/educational_scenes/"
            "free_fall_voice_ready.json"
        )

        self.package = json.loads(
            source.read_text(
                encoding="utf-8"
            )
        )

    def test_safe_topic_name(self):

        self.assertEqual(
            create_safe_name("Free Fall"),
            "Free_Fall",
        )

    def test_special_characters(self):

        self.assertEqual(
            create_safe_name(
                "AI/ML: Gradient Descent!"
            ),
            "AI_ML_Gradient_Descent",
        )

    def test_empty_safe_name(self):

        self.assertEqual(
            create_safe_name("!!!"),
            "educational_video",
        )

    def test_render_command(self):

        command = build_render_command(
            "Scene_01",
            self.directory,
        )

        self.assertIn("manim", command)

        self.assertIn(
            "720,1280",
            command,
        )

        self.assertIn(
            "EducationalSceneRenderer",
            command,
        )

    def test_invalid_aspect_ratio(self):

        with self.assertRaises(ValueError):

            build_render_command(
                "Scene_01",
                self.directory,
                width=1280,
                height=720,
            )

    def test_invalid_fps(self):

        with self.assertRaises(ValueError):

            build_render_command(
                "Scene_01",
                self.directory,
                fps=10,
            )

    def test_find_rendered_video(self):

        video = (
            self.directory / "Scene_01.mp4"
        )

        video.touch()

        result = find_rendered_video(
            self.directory,
            "Scene_01",
        )

        self.assertEqual(
            result,
            video.resolve(),
        )

    def test_missing_rendered_video(self):

        with self.assertRaises(RuntimeError):

            find_rendered_video(
                self.directory,
                "Missing",
            )

    def test_duplicate_rendered_video(self):

        first = self.directory / "first"
        second = self.directory / "second"

        first.mkdir()
        second.mkdir()

        (first / "Scene_01.mp4").touch()
        (second / "Scene_01.mp4").touch()

        with self.assertRaises(RuntimeError):

            find_rendered_video(
                self.directory,
                "Scene_01",
            )

    def test_invalid_scene_number(self):

        with self.assertRaises(ValueError):

            render_single_scene(
                package_path="unused.json",
                scene_number=7,
                output_name="Invalid",
                media_dir=self.directory,
            )

    def test_invalid_package_status(self):

        package = deepcopy(self.package)

        package["status"] = "draft"

        with self.assertRaises(ValueError):

            render_all_educational_scenes(
                package,
                output_dir=self.directory,
            )

    def test_unsupported_3d(self):

        package = deepcopy(self.package)

        package["dimension"] = "3d"

        with self.assertRaises(
            NotImplementedError
        ):

            render_all_educational_scenes(
                package,
                output_dir=self.directory,
            )

    def test_missing_instruction(self):

        package = deepcopy(self.package)

        package["scenes"][0][
            "animation_instruction"
        ] = None

        with self.assertRaises(ValueError):

            render_all_educational_scenes(
                package,
                output_dir=self.directory,
            )

    @patch(
        "stem_engine.automatic_scene_renderer."
        "validate_rendered_scenes"
    )
    @patch(
        "stem_engine.automatic_scene_renderer."
        "render_single_scene"
    )
    @patch(
        "stem_engine.automatic_scene_renderer."
        "validate_rendering_environment"
    )
    def test_automatic_six_scene_rendering(
        self,
        mock_environment,
        mock_render,
        mock_validate,
    ):

        mock_environment.return_value = True

        mock_render.side_effect = [
            str(
                self.directory
                / f"Scene_{i:02d}.mp4"
            )
            for i in range(1, 7)
        ]

        mock_validate.return_value = [
            {
                "path": str(
                    self.directory
                    / f"Scene_{i:02d}.mp4"
                ),
                "scene_number": i,
                "duration_seconds": 10.0,
            }
            for i in range(1, 7)
        ]

        result = render_all_educational_scenes(
            self.package,
            output_dir=self.directory,
        )

        self.assertEqual(
            mock_render.call_count,
            6,
        )

        self.assertEqual(
            result["status"],
            "rendering_completed",
        )

        self.assertEqual(
            len(result["visual_paths"]),
            6,
        )

        numbers = [
            call.kwargs["scene_number"]
            for call in mock_render.call_args_list
        ]

        self.assertEqual(
            numbers,
            [1, 2, 3, 4, 5, 6],
        )

        self.assertTrue(
            Path(
                result["manifest_path"]
            ).is_file()
        )

        self.assertEqual(
            self.package["status"],
            "voice_ready",
        )

    @patch(
        "stem_engine.automatic_scene_renderer."
        "render_single_scene"
    )
    @patch(
        "stem_engine.automatic_scene_renderer."
        "validate_rendering_environment"
    )
    def test_stop_on_render_failure(
        self,
        mock_environment,
        mock_render,
    ):

        mock_environment.return_value = True

        mock_render.side_effect = RuntimeError(
            "Simulated rendering failure."
        )

        with self.assertRaises(RuntimeError):

            render_all_educational_scenes(
                self.package,
                output_dir=self.directory,
            )

        self.assertEqual(
            mock_render.call_count,
            1,
        )


if __name__ == "__main__":

    unittest.main(verbosity=2)
