
from copy import deepcopy
import unittest

from stem_engine.educational_scene_package import (
    create_scene_package,
    validate_scene_package,
    build_voice_input,
)


class TestEducationalScenePackage(unittest.TestCase):

    def setUp(self):
        self.package = create_scene_package(
            topic="Free Fall Under Gravity",
            subject="Physics",
            level="beginner",
            dimension="2d",
            target_duration=60,
        )

    def test_six_scenes(self):
        self.assertEqual(len(self.package["scenes"]), 6)

    def test_scene_order(self):
        numbers = [
            scene["scene_number"]
            for scene in self.package["scenes"]
        ]
        self.assertEqual(numbers, [1, 2, 3, 4, 5, 6])

    def test_valid_package(self):
        result = validate_scene_package(self.package)
        self.assertTrue(result["valid"])

    def test_duration(self):
        total = sum(
            scene["estimated_duration"]
            for scene in self.package["scenes"]
        )
        self.assertAlmostEqual(total, 60)

    def test_vertical_aspect_ratio(self):
        self.assertEqual(
            self.package["aspect_ratio"], "9:16"
        )

    def test_missing_scene(self):
        package = deepcopy(self.package)
        package["scenes"].pop()

        result = validate_scene_package(package)
        self.assertFalse(result["valid"])

    def test_incorrect_order(self):
        package = deepcopy(self.package)
        package["scenes"][0]["scene_number"] = 5

        result = validate_scene_package(package)
        self.assertFalse(result["valid"])

    def test_empty_topic(self):
        with self.assertRaises(ValueError):
            create_scene_package("", "Physics")

    def test_invalid_level(self):
        with self.assertRaises(ValueError):
            create_scene_package(
                "Free Fall",
                "Physics",
                level="unknown",
            )

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            create_scene_package(
                "Free Fall",
                "Physics",
                target_duration=-10,
            )

    def test_missing_narration(self):
        with self.assertRaises(ValueError):
            build_voice_input(self.package)

    def test_voice_agent_input(self):
        package = deepcopy(self.package)

        for scene in package["scenes"]:
            scene["narration"] = (
                f"Test narration for scene "
                f"{scene['scene_number']}."
            )

        voice_input = build_voice_input(package)

        self.assertEqual(len(voice_input["scenes"]), 6)

        self.assertEqual(
            voice_input["scenes"][0]["narration"],
            "Test narration for scene 1.",
        )

    def test_factual_accuracy_not_assumed(self):
        self.assertFalse(
            self.package["factual_accuracy_verified"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
