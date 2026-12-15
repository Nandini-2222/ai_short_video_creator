
import json
from pathlib import Path

from stem_engine.unified_topic_planner import (
    create_unified_topic_plan,
)

from stem_engine.unified_scene_adapter import (
    build_specialized_scene_package,
    validate_specialized_instruction,
)

from stem_engine.educational_scene_package import (
    validate_scene_package,
    build_voice_input,
)

from stem_engine.educational_narration_engine import (
    improve_educational_narration,
    validate_narration_segments,
)

from stem_engine.segment_voice_integration import (
    build_segment_voice_input,
)


topics = [

    ("Free Fall", "auto"),

    ("Projectile Motion", "auto"),

    ("Projectile Motion", "3d"),

    ("Water Molecule", "auto"),

    ("Water Molecule", "2d"),

    ("Methane", "auto"),

    ("Gradient Descent", "auto"),

    ("K-Means Clustering", "auto"),

    ("Artificial Neural Network", "auto"),

    ("Ohm's Law", "auto"),

    ("Ohm's Law", "3d"),

]


output_dir = Path(
    "outputs/unified_adapter_tests"
)

output_dir.mkdir(
    parents=True,
    exist_ok=True,
)


passed = 0

total_scenes = 0

total_segments = 0


print("=" * 60)
print("UNIFIED SCENE ADAPTER TESTS")
print("=" * 60)


for index, (topic, dimension) in enumerate(
    topics,
    start=1,
):

    print("\n" + "-" * 60)

    print("TOPIC:", topic)

    plan = create_unified_topic_plan(
        topic=topic,
        level="beginner",
        dimension=dimension,
    )

    assert plan["specialized"]

    package = build_specialized_scene_package(
        plan
    )

    assert package["status"] == (
        "instructions_ready"
    )

    assert validate_scene_package(
        package
    )["valid"]

    assert len(package["scenes"]) == 6

    for scene in package["scenes"]:

        assert validate_specialized_instruction(
            scene["animation_instruction"]
        )

    mechanism = package["scenes"][2]

    assert mechanism["render_type"] == (
        "specialized_animation"
    )

    assert mechanism["visual_dimension"] == (
        plan["selected_dimension"]
    )

    assert mechanism["specialized_rendering"][
        "model"
    ] == plan["model"]

    voice_input = build_voice_input(package)

    assert len(voice_input["scenes"]) == 6

    package = improve_educational_narration(
        package,
        words_per_minute=150,
    )

    assert package["status"] == (
        "instructions_ready"
    )

    for scene in package["scenes"]:

        assert validate_narration_segments(
            scene
        )

    segment_input = build_segment_voice_input(
        package
    )

    assert len(
        segment_input["mapping"]
    ) == 6

    assert len(
        segment_input["script"]["scenes"]
    ) == 6

    assert package["additional_ai_calls"] == 0

    output_path = (
        output_dir / f"topic_{index:02d}.json"
    )

    output_path.write_text(
        json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    passed += 1

    total_scenes += len(package["scenes"])

    total_segments += len(
        segment_input["mapping"]
    )

    print("PASS: Scene package validation")

    print("PASS: Specialized rendering metadata")

    print("PASS: Narration preparation")

    print("PASS: Segment voice input")

    print("PASS: JSON checkpoint")


print("\n" + "=" * 60)

print("Topic integration tests:", passed)

print("Total educational scenes:", total_scenes)

print("Total narration segments:", total_segments)

print("Additional AI calls: 0")

print("Audio files generated: 0")

print("Videos rendered: 0")

print("ALL UNIFIED SCENE ADAPTER TESTS PASSED")

print("=" * 60)
