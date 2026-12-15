
from stem_engine.hybrid_generator import (
    generate_hybrid_instruction,
)

from stem_engine.scene_content_generator import (
    generate_scene_content,
)

from stem_engine.scene_instruction_builder import (
    build_scene_instructions,
)

from stem_engine.educational_narration_engine import (
    improve_educational_narration,
    validate_narration_segments,
)

from stem_engine.segment_voice_integration import (
    build_segment_voice_input,
)


topics = [
    "Free Fall",
    "Photosynthesis",
]


for topic in topics:

    print("\n" + "=" * 60)
    print("TOPIC:", topic)
    print("=" * 60)

    hybrid = generate_hybrid_instruction(
        topic=topic,
        level="beginner",
        dimension="2d",
    )

    assert hybrid["status"] == "success"

    content = generate_scene_content(hybrid)

    assert content["status"] == "content_ready"

    instructions = build_scene_instructions(
        content
    )

    assert instructions["status"] == (
        "instructions_ready"
    )

    original_narrations = [
        scene["narration"]
        for scene in instructions["scenes"]
    ]

    prepared = improve_educational_narration(
        instructions,
        words_per_minute=150,
    )

    assert prepared["status"] == (
        "instructions_ready"
    )

    print("PASS: Instruction status preserved")

    assert len(prepared["scenes"]) == 6

    print("PASS: All six scenes preserved")

    for scene in prepared["scenes"]:

        assert validate_narration_segments(scene)

        assert scene["animation_instruction"]

    print("PASS: All narration segments validated")

    print("PASS: Animation instructions preserved")

    voice_input = build_segment_voice_input(
        prepared
    )

    segment_count = len(
        voice_input["mapping"]
    )

    assert segment_count >= 6

    print("PASS: Segment voice input generated")

    if topic == "Free Fall":

        for original, scene in zip(
            original_narrations,
            prepared["scenes"],
        ):

            expected = " ".join(original.split())

            if expected[-1] not in ".!?":
                expected += "."

            assert expected == scene["narration"]

        print(
            "PASS: Improved Free Fall narration preserved"
        )

    if topic == "Photosynthesis":

        mechanism = prepared["scenes"][2]

        assert mechanism["narration_mode"] == (
            "stage_based"
        )

        assert len(
            mechanism["narration_segments"]
        ) >= 2

        print(
            "PASS: Stage-based narration prepared"
        )

    print("Total segments:", segment_count)

    print(
        "Additional AI calls:",
        prepared["narration_report"][
            "additional_ai_calls"
        ],
    )


print("\n" + "=" * 60)
print("ALL PIPELINE NARRATION TESTS PASSED")
print("=" * 60)
