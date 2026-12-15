
import unittest
from copy import deepcopy
from unittest.mock import patch

from stem_engine.hybrid_generator import (
    generate_hybrid_instruction,
)

from stem_engine.scene_content_generator import (
    generate_scene_content,
)

from stem_engine.scene_instruction_builder import (
    build_scene_instructions,
    validate_render_instruction,
    SCENE_RENDER_TYPES,
)

from stem_engine.educational_scene_package import (
    build_voice_input,
)


class TestSceneInstructionBuilder(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.packages = {}
        cls.content_packages = {}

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
                "Unexpected AI request."
            ),
        ):

            for topic in topics:

                hybrid = generate_hybrid_instruction(
                    topic
                )

                if hybrid["status"] != "success":
                    raise RuntimeError(hybrid)

                content = generate_scene_content(
                    hybrid
                )

                cls.content_packages[topic] = content

                cls.packages[topic] = (
                    build_scene_instructions(content)
                )

    def test_six_instructions(self):

        for package in self.packages.values():

            self.assertEqual(
                len(package["scenes"]), 6
            )

            for scene in package["scenes"]:

                self.assertIsInstance(
                    scene["animation_instruction"],
                    dict,
                )

    def test_all_instructions_valid(self):

        for topic, package in self.packages.items():

            for scene in package["scenes"]:

                with self.subTest(
                    topic=topic,
                    scene=scene["scene_number"],
                ):

                    result = validate_render_instruction(
                        scene["animation_instruction"]
                    )

                    self.assertTrue(
                        result["valid"],
                        result["errors"],
                    )

    def test_distinct_render_types(self):

        for package in self.packages.values():

            types = tuple(
                scene["render_type"]
                for scene in package["scenes"]
            )

            self.assertEqual(
                types, SCENE_RENDER_TYPES
            )

    def test_motion_component(self):

        scene = self.packages[
            "Free Fall"
        ]["scenes"][2]

        self.assertEqual(
            scene["component_type"], "motion"
        )

    def test_graph_component(self):

        scene = self.packages[
            "Gradient Descent"
        ]["scenes"][2]

        self.assertEqual(
            scene["component_type"], "graph"
        )

    def test_process_component(self):

        scene = self.packages[
            "Photosynthesis"
        ]["scenes"][2]

        self.assertEqual(
            scene["component_type"], "process"
        )

    def test_network_component(self):

        scene = self.packages[
            "Artificial Neural Network"
        ]["scenes"][2]

        self.assertEqual(
            scene["component_type"], "network"
        )

    def test_free_fall_units(self):

        scene = self.packages[
            "Free Fall"
        ]["scenes"][1]

        self.assertIn(
            "metres",
            scene["narration"],
        )

        self.assertTrue(
            any(
                "m/s²" in line
                for line in scene[
                    "animation_instruction"
                ]["config"]["lines"]
            )
        )

    def test_free_fall_results(self):

        scene = self.packages[
            "Free Fall"
        ]["scenes"][4]

        self.assertIn(
            "1.43 seconds",
            scene["narration"],
        )

        self.assertIn(
            "14.01 metres per second",
            scene["narration"],
        )

    def test_source_component_preserved(self):

        for package in self.packages.values():

            nested = package["scenes"][2][
                "animation_instruction"
            ]["config"]["component_instruction"]

            self.assertEqual(
                nested,
                package["source_instruction"],
            )

    def test_original_package_unchanged(self):

        for package in self.content_packages.values():

            self.assertEqual(
                package["status"], "content_ready"
            )

            for scene in package["scenes"]:

                self.assertIsNone(
                    scene["animation_instruction"]
                )

    def test_invalid_render_type(self):

        instruction = deepcopy(
            self.packages["Free Fall"]["scenes"][0][
                "animation_instruction"
            ]
        )

        instruction["render_type"] = "unknown"

        self.assertFalse(
            validate_render_instruction(
                instruction
            )["valid"]
        )

    def test_missing_nested_instruction(self):

        instruction = deepcopy(
            self.packages["Free Fall"]["scenes"][2][
                "animation_instruction"
            ]
        )

        instruction["config"][
            "component_instruction"
        ] = None

        self.assertFalse(
            validate_render_instruction(
                instruction
            )["valid"]
        )

    def test_voice_compatibility(self):

        for package in self.packages.values():

            voice_input = build_voice_input(package)

            self.assertEqual(
                len(voice_input["scenes"]), 6
            )

    def test_instructions_ready_status(self):

        for package in self.packages.values():

            self.assertEqual(
                package["status"],
                "instructions_ready",
            )

    def test_accuracy_not_assumed(self):

        for package in self.packages.values():

            self.assertFalse(
                package["factual_accuracy_verified"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
