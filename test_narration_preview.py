
import json
from pathlib import Path

from stem_engine.hybrid_generator import (
    generate_hybrid_instruction,
)

from stem_engine.scene_content_generator import (
    generate_scene_content,
)

from stem_engine.educational_narration_engine import (
    improve_educational_narration,
)


topic = "Photosynthesis"

hybrid_result = generate_hybrid_instruction(
    topic
)

original = generate_scene_content(
    hybrid_result
)

updated = improve_educational_narration(
    original
)

print("\n" + "=" * 60)
print("ORIGINAL SCENE 3 NARRATION")
print("=" * 60)

print(
    original["scenes"][2]["narration"]
)

print("\n" + "=" * 60)
print("UPDATED SCENE 3 NARRATION")
print("=" * 60)

print(
    updated["scenes"][2]["narration"]
)

print("\n" + "=" * 60)
print("INDIVIDUAL NARRATION SEGMENTS")
print("=" * 60)

for segment in updated["scenes"][2][
    "narration_segments"
]:

    print(
        "\nSegment:",
        segment["segment_number"],
    )

    print("Label:", segment["label"])

    print(
        "Narration:",
        segment["narration"],
    )

    print(
        "Words:",
        segment["word_count"],
    )

print("\n" + "=" * 60)
print("NARRATION REPORT")
print("=" * 60)

print(
    json.dumps(
        updated["narration_report"],
        indent=4,
    )
)

output = Path(
    "outputs/educational_scenes/"
    "photosynthesis_narration_ready.json"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True,
)

output.write_text(
    json.dumps(
        updated,
        indent=4,
        ensure_ascii=False,
    ),
    encoding="utf-8",
)

print("\nSaved:", output.resolve())
