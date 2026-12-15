
import unittest
from copy import deepcopy
from unittest.mock import patch

from stem_engine.hybrid_generator import (
    generate_hybrid_instruction,
)

from stem_engine.scene_content_generator import (
    generate_scene_content,
    extract_component_content,
)

from stem_engine.educational_scene_package import (
    build_voice_input,
)


class TestSceneContentGenerator(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.packages = {}

        topics = [
            "Free Fall",
            "Gradient Descent",
            "Photosynthesis",
            "Artificial Neural Network",
        ]

        with patch(
            "stem_engine.hybrid_generator."
            "generate_structured_animation_instruction",
            side_effect=AssertionError(
                "AI should not be called in this test."
            ),
        ):

            for topic in topics:

                result = generate_hybrid_instruction(
                    topic
                )

                if result["status"] != "success":
                    raise RuntimeError(result)

                cls.packages[topic] = (
                    generate_scene_content(result)
                )

    def test_free_fall(self):
        package = self.packages["Free Fall"]
        self.assertEqual(
            package["source_component"], "motion"
        )

    def test_gradient_descent(self):
        package = self.packages["Gradient Descent"]
        self.assertEqual(
            package["source_component"], "graph"
        )

    def test_photosynthesis(self):
        package = self.packages["Photosynthesis"]
        self.assertEqual(
            package["source_component"], "process"
        )

    def test_neural_network(self):
        package = self.packages["Artificial Neural Network"]
        self.assertEqual(
            package["source_component"], "network"
        )

    def test_all_topics_have_six_scenes(self):

        for topic, package in self.packages.items():
            with self.subTest(topic=topic):
                self.assertEqual(
                    len(package["scenes"]), 6
                )

    def test_all_scenes_have_narration(self):

        for package in self.packages.values():
            for scene in package["scenes"]:
                self.assertTrue(
                    scene["narration"].strip()
                )

    def test_distinct_visual_strategies(self):

        for package in self.packages.values():

            strategies = [
                scene["visual_strategy"]
                for scene in package["scenes"]
            ]

            self.assertEqual(
                len(set(strategies)), 6
            )

    def test_source_instruction_preserved(self):

        for package in self.packages.values():
            self.assertIsInstance(
                package["source_instruction"],
                dict,
            )

    def test_free_fall_calculated_results(self):

        package = self.packages["Free Fall"]

        results = package[
            "educational_content"
        ]["results"]

        self.assertTrue(
            any(
                item["label"] == "Impact Time"
                for item in results
            )
        )

    def test_voice_input_compatibility(self):

        for package in self.packages.values():

            voice_input = build_voice_input(
                package
            )

            self.assertEqual(
                len(voice_input["scenes"]), 6
            )

    def test_invalid_hybrid_result(self):

        with self.assertRaises(ValueError):

            generate_scene_content({
                "status": "generation_failed"
            })

    def test_unsupported_component(self):

        with self.assertRaises(ValueError):

            extract_component_content({
                "component_type": "unknown",
                "config": {},
            })

    def test_content_ready_status(self):

        for package in self.packages.values():
            self.assertEqual(
                package["status"],
                "content_ready",
            )

    def test_no_false_accuracy_claim(self):

        for package in self.packages.values():
            self.assertFalse(
                package["factual_accuracy_verified"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
