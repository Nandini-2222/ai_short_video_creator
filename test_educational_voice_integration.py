
import json
import unittest
import tempfile
import wave

from copy import deepcopy
from pathlib import Path

from stem_engine.educational_voice_integration import (
    measure_audio_duration,
    attach_voice_package,
    save_voice_ready_package,
)


class TestEducationalVoiceIntegration(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.directory = Path(self.temp.name)

        source = Path(
            "outputs/educational_scenes/"
            "free_fall_six_scenes.json"
        )

        self.package = json.loads(
            source.read_text(encoding="utf-8")
        )

        self.voice = {
            "status": "completed",
            "scene_count": 6,
            "scenes": [],
        }

        for scene in self.package["scenes"]:

            number = scene["scene_number"]

            path = self.directory / (
                f"scene_{number:02d}.wav"
            )

            self.create_wav(
                path,
                duration=number,
            )

            self.voice["scenes"].append({
                "scene_number": number,
                "path": str(path),
                "narration": scene["narration"],
                "duration_seconds": number,
            })

        combined = (
            self.directory / "full_narration.wav"
        )

        self.create_wav(
            combined,
            duration=21,
        )

        self.voice["combined_audio"] = str(
            combined
        )

    @staticmethod
    def create_wav(path, duration):

        sample_rate = 8000

        with wave.open(str(path), "wb") as audio:

            audio.setnchannels(1)
            audio.setsampwidth(2)
            audio.setframerate(sample_rate)

            audio.writeframes(
                b"\x00\x00"
                * int(sample_rate * duration)
            )

    def test_measure_duration(self):

        path = self.voice["scenes"][0]["path"]

        self.assertAlmostEqual(
            measure_audio_duration(path),
            1.0,
        )

    def test_voice_ready(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        self.assertEqual(
            result["status"],
            "voice_ready",
        )

    def test_total_duration(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        self.assertAlmostEqual(
            result["actual_duration"],
            21.0,
        )

    def test_individual_scene_durations(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        durations = [
            scene["duration_seconds"]
            for scene in result["scenes"]
        ]

        self.assertEqual(
            durations,
            [1, 2, 3, 4, 5, 6],
        )

    def test_instruction_duration(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        for scene in result["scenes"]:

            self.assertEqual(
                scene["animation_instruction"][
                    "duration_seconds"
                ],
                scene["duration_seconds"],
            )

    def test_scene_timeline(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        self.assertEqual(
            result["scenes"][0][
                "start_time_seconds"
            ],
            0,
        )

        self.assertEqual(
            result["scenes"][-1][
                "end_time_seconds"
            ],
            21,
        )

        for previous, current in zip(
            result["scenes"],
            result["scenes"][1:],
        ):

            self.assertEqual(
                previous["end_time_seconds"],
                current["start_time_seconds"],
            )

    def test_missing_scene(self):

        voice = deepcopy(self.voice)
        voice["scenes"].pop()

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_incorrect_scene_order(self):

        voice = deepcopy(self.voice)

        voice["scenes"][0][
            "scene_number"
        ] = 5

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_missing_audio_file(self):

        voice = deepcopy(self.voice)

        voice["scenes"][0]["path"] = str(
            self.directory / "missing.wav"
        )

        with self.assertRaises(FileNotFoundError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_narration_mismatch(self):

        voice = deepcopy(self.voice)

        voice["scenes"][0]["narration"] = (
            "Unrelated narration."
        )

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_missing_combined_audio(self):

        voice = deepcopy(self.voice)
        voice["combined_audio"] = ""

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_combined_duration_mismatch(self):

        self.create_wav(
            self.voice["combined_audio"],
            duration=10,
        )

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                self.voice,
            )

    def test_duplicate_audio_path(self):

        voice = deepcopy(self.voice)

        voice["scenes"][1]["path"] = (
            voice["scenes"][0]["path"]
        )

        with self.assertRaises(ValueError):

            attach_voice_package(
                self.package,
                voice,
            )

    def test_original_package_unchanged(self):

        attach_voice_package(
            self.package,
            self.voice,
        )

        self.assertEqual(
            self.package["status"],
            "instructions_ready",
        )

        self.assertIsNone(
            self.package["actual_duration"]
        )

    def test_save_package(self):

        result = attach_voice_package(
            self.package,
            self.voice,
        )

        path = save_voice_ready_package(
            result,
            self.directory / "voice_ready.json",
        )

        saved = json.loads(
            Path(path).read_text(
                encoding="utf-8"
            )
        )

        self.assertEqual(
            saved["status"],
            "voice_ready",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
