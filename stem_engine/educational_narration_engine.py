
from copy import deepcopy
import re

from .educational_scene_package import (
    validate_scene_package,
    build_voice_input,
)


def count_words(text):
    """Count narration words."""

    return len(text.split())


def normalize_sentence(text):
    """Convert text into a complete sentence."""

    if not isinstance(text, str):
        raise ValueError("Narration must be text.")

    text = " ".join(text.split())

    if not text:
        raise ValueError("Narration cannot be empty.")

    if text[-1] not in ".!?":
        text += "."

    return text


def build_narration_segment(
    segment_number,
    label,
    narration,
    visual_reference,
):
    """Create a reusable narration segment."""

    narration = normalize_sentence(narration)

    return {
        "segment_number": segment_number,
        "label": label,
        "narration": narration,
        "word_count": count_words(narration),
        "visual_reference": deepcopy(
            visual_reference
        ),
        "audio_path": None,
        "duration_seconds": None,
        "start_time_seconds": None,
        "end_time_seconds": None,
    }


def build_process_narration(stages):
    """Create one narration segment for every stage."""

    if not isinstance(stages, list) or len(stages) < 2:
        raise ValueError(
            "At least two process stages are required."
        )

    segments = []

    for index, stage in enumerate(stages, start=1):

        label = stage.get("label", "").strip()

        description = stage.get(
            "description", ""
        ).strip()

        if not label:
            raise ValueError(
                f"Missing label in stage {index}."
            )

        if not description:
            raise ValueError(
                f"Missing explanation in stage {index}."
            )

        narration = (
            f"Stage {index}: {label}. "
            f"{normalize_sentence(description)}"
        )

        segment = build_narration_segment(
            segment_number=index,
            label=label,
            narration=narration,
            visual_reference={
                "type": "process_stage",
                "stage_index": index - 1,
                "stage_label": label,
            },
        )

        segments.append(segment)

    return segments


def build_standard_narration(scene):
    """Preserve existing narration for other scenes."""

    return [
        build_narration_segment(
            segment_number=1,
            label=scene["scene_title"],
            narration=scene["narration"],
            visual_reference={
                "type": "whole_scene",
                "scene_number": scene["scene_number"],
            },
        )
    ]


def validate_narration_segments(scene):
    """Validate segment order and narration consistency."""

    segments = scene.get("narration_segments")

    if not isinstance(segments, list) or not segments:
        raise ValueError(
            "Narration segments are missing."
        )

    expected_numbers = list(
        range(1, len(segments) + 1)
    )

    actual_numbers = [
        segment["segment_number"]
        for segment in segments
    ]

    if actual_numbers != expected_numbers:
        raise ValueError(
            "Narration segment order is incorrect."
        )

    for segment in segments:

        narration = segment.get("narration", "")

        if not narration.strip():
            raise ValueError(
                "Empty narration segment."
            )

        if segment["word_count"] != count_words(
            narration
        ):
            raise ValueError(
                "Narration word count mismatch."
            )

    combined = " ".join(
        segment["narration"]
        for segment in segments
    )

    expected = " ".join(
        scene["narration"].split()
    )

    if combined != expected:
        raise ValueError(
            "Scene and segment narration do not match."
        )

    return True


def improve_educational_narration(
    content_package,
    words_per_minute=150,
):
    """
    Improve narration using existing educational data.

    No additional AI model calls are required.
    """

    if words_per_minute <= 0:
        raise ValueError(
            "Speech rate must be positive."
        )

    package = deepcopy(content_package)

    if package.get("status") not in (
    "content_ready",
    "instructions_ready",
):
        raise ValueError(
            "Scene content or animation instructions "
            "must be ready."
        )

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    component = package["source_component"]

    content = package["educational_content"]

    original_word_count = sum(
        count_words(scene["narration"])
        for scene in package["scenes"]
    )

    total_segments = 0

    for scene in package["scenes"]:

        number = scene["scene_number"]

        if number == 3 and component == "process":

            stages = content["visual_data"]["stages"]

            segments = build_process_narration(
                stages
            )

            scene["narration_mode"] = (
                "stage_based"
            )

        else:

            segments = build_standard_narration(
                scene
            )

            scene["narration_mode"] = (
                "scene_based"
            )

        scene["narration_segments"] = segments

        scene["narration"] = " ".join(
            segment["narration"]
            for segment in segments
        )

        scene["narration_word_count"] = count_words(
            scene["narration"]
        )

        scene["estimated_narration_duration"] = round(
            scene["narration_word_count"]
            / words_per_minute
            * 60,
            3,
        )

        validate_narration_segments(scene)

        total_segments += len(segments)

    total_words = sum(
        scene["narration_word_count"]
        for scene in package["scenes"]
    )

    estimated_duration = round(
        total_words / words_per_minute * 60,
        3,
    )

    package["total_narration_words"] = total_words

    package["narration_report"] = {
        "status": "prepared",
        "component_type": component,
        "original_word_count": original_word_count,
        "updated_word_count": total_words,
        "total_segments": total_segments,
        "words_per_minute": words_per_minute,
        "estimated_duration_seconds": (
            estimated_duration
        ),
        "target_duration_seconds": (
            package["target_duration"]
        ),
        "requires_segment_audio": (
            component == "process"
        ),
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
    }

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    build_voice_input(package)

    print("[NARRATION ENGINE] Topic:", package["topic"])

    print(
        "[NARRATION ENGINE] Component:",
        component,
    )

    print(
        "[NARRATION ENGINE] Original words:",
        original_word_count,
    )

    print(
        "[NARRATION ENGINE] Updated words:",
        total_words,
    )

    print(
        "[NARRATION ENGINE] Total segments:",
        total_segments,
    )

    print(
        "[NARRATION ENGINE] Estimated duration:",
        estimated_duration,
    )

    return package
