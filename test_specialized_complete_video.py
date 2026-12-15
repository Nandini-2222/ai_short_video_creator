
import json
import sys

from pathlib import Path
from uuid import uuid4

from stem_engine.unified_topic_planner import (
    create_unified_topic_plan,
)

from stem_engine.unified_scene_adapter import (
    build_specialized_scene_package,
)

from stem_engine.educational_narration_engine import (
    improve_educational_narration,
)

from stem_engine.segment_voice_integration import (
    generate_segment_educational_voice,
)

from stem_engine.automatic_scene_renderer import (
    render_all_educational_scenes,
)

from stem_engine.educational_video_assembly import (
    assemble_educational_video,
)


topic = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "Free Fall"
)

dimension = (
    sys.argv[2]
    if len(sys.argv) > 2
    else "auto"
)


run_dir = (
    Path("outputs/specialized_video_tests")
    / uuid4().hex[:10]
).resolve()

run_dir.mkdir(
    parents=True,
    exist_ok=False,
)


def save_checkpoint(name, data):

    path = run_dir / name

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )


print("=" * 60)
print("COMPLETE SPECIALIZED VIDEO TEST")
print("Topic:", topic)
print("Dimension:", dimension)
print("=" * 60)


print("\nSTAGE 1: Topic planning")

plan = create_unified_topic_plan(
    topic=topic,
    level="beginner",
    dimension=dimension,
)

assert plan["specialized"]

save_checkpoint("01_plan.json", plan)


print("\nSTAGE 2: Educational scene package")

package = build_specialized_scene_package(
    plan
)

assert package["status"] == "instructions_ready"

save_checkpoint("02_instructions.json", package)


print("\nSTAGE 3: Narration preparation")

package = improve_educational_narration(
    package,
    words_per_minute=150,
)

save_checkpoint("03_narration.json", package)


print("\nSTAGE 4: Voice generation")

voice_package = generate_segment_educational_voice(
    educational_package=package,
    output_dir=run_dir / "audio",
    rate=150,
)

assert voice_package["status"] == "voice_ready"

save_checkpoint("04_voice.json", voice_package)


print("\nSTAGE 5: Automatic rendering")

render_result = render_all_educational_scenes(
    educational_package=voice_package,
    width=720,
    height=1280,
    fps=30,
)

assert render_result["status"] == "rendering_completed"

assert len(render_result["visual_paths"]) == 6

save_checkpoint("05_render.json", render_result)


print("\nSTAGE 6: Final video assembly")

final_package = assemble_educational_video(
    educational_package=render_result[
        "educational_package"
    ],
    visual_paths=render_result["visual_paths"],
    output_dir=run_dir / "video",
    width=720,
    height=1280,
    fps=30,
)

assert final_package["status"] == "video_ready"

save_checkpoint("06_final.json", final_package)


print("\n" + "=" * 60)

print("Topic:", topic)

print(
    "Selected dimension:",
    plan["selected_dimension"],
)

print("Engine:", plan["engine"])

print("Model:", plan["model"])

print("Scenes rendered: 6")

print("Additional AI calls: 0")

print(
    "Final video:",
    final_package["final_video"],
)

print("Output directory:", run_dir)

print("COMPLETE SPECIALIZED VIDEO TEST PASSED")

print("=" * 60)
