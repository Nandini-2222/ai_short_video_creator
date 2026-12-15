
import json
from pathlib import Path
from copy import deepcopy

from stem_engine.scene_instruction_builder import (
    build_scene_instructions,
)

from stem_engine.segment_voice_integration import (
    generate_segment_educational_voice,
)

from stem_engine.educational_voice_integration import (
    save_voice_ready_package,
)


input_path = Path(
    "outputs/educational_scenes/"
    "photosynthesis_narration_ready.json"
)

content = json.loads(
    input_path.read_text(
        encoding="utf-8"
    )
)

instructions = build_scene_instructions(
    content
)

# Preserve the narration segments if the instruction
# builder does not carry the additional fields forward.
for source, target in zip(
    content["scenes"],
    instructions["scenes"],
):

    if source["scene_number"] != target["scene_number"]:
        raise ValueError("Scene order mismatch.")

    for key in (
        "narration",
        "narration_segments",
        "narration_mode",
        "narration_word_count",
        "estimated_narration_duration",
    ):

        target[key] = deepcopy(
            source[key]
        )

instructions["narration_report"] = deepcopy(
    content["narration_report"]
)

instructions["total_narration_words"] = (
    content["total_narration_words"]
)

print("\nGenerating segment-level audio...\n")

result = generate_segment_educational_voice(
    instructions
)

print("\n" + "=" * 60)
print("SCENE 3 SEGMENT TIMINGS")
print("=" * 60)

scene = result["scenes"][2]

for segment in scene["narration_segments"]:

    print(
        "\nSegment:",
        segment["segment_number"],
    )

    print(
        "Label:",
        segment["label"],
    )

    print(
        "Narration:",
        segment["narration"],
    )

    print(
        "Duration:",
        segment["duration_seconds"],
    )

    print(
        "Start:",
        segment["start_time_seconds"],
    )

    print(
        "End:",
        segment["end_time_seconds"],
    )

    print(
        "Audio:",
        segment["audio_path"],
    )

print("\n" + "=" * 60)
print("SEGMENT VOICE REPORT")
print("=" * 60)

print(
    json.dumps(
        result["segment_voice_report"],
        indent=4,
    )
)

output = save_voice_ready_package(
    result,
    "outputs/educational_scenes/"
    "photosynthesis_segment_voice_ready.json",
)

print("\nStatus:", result["status"])

print(
    "Scene 3 duration:",
    scene["duration_seconds"],
)

print(
    "Full narration duration:",
    result["actual_duration"],
)

print(
    "Scene 3 audio:",
    scene["audio_path"],
)

print(
    "Combined narration:",
    result["combined_audio"],
)

print("Saved:", output)
