
"""
Execute individual educational generation stages
inside the Manim Python environment.
"""

import argparse
import json
import traceback
from pathlib import Path


def prepare_script(blueprint):

    from stem_engine.unified_topic_planner import (
        create_unified_topic_plan,
    )

    from stem_engine.unified_scene_adapter import (
        build_specialized_scene_package,
    )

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
    )

    from stem_engine.educational_pipeline import (
        require_status,
    )

    topic = blueprint["topic"]
    level = blueprint["level"]
    dimension = blueprint["dimension"]

    print("[SCRIPT WORKER] Topic:", topic)
    print("[SCRIPT WORKER] Level:", level)
    print("[SCRIPT WORKER] Dimension:", dimension)

    plan = create_unified_topic_plan(
        topic=topic,
        level=level,
        dimension=dimension,
    )

    require_status(
        plan,
        "unified_topic_plan_ready",
        "topic_planning",
    )

    print("[SCRIPT WORKER] Engine:", plan["engine"])

    if plan["specialized"]:

        package = build_specialized_scene_package(
            plan
        )

        require_status(
            package,
            "instructions_ready",
            "specialized_scene_generation",
        )

    else:

        hybrid = generate_hybrid_instruction(
            topic=topic,
            level=level,
            dimension=plan["selected_dimension"],
        )

        require_status(
            hybrid,
            "success",
            "hybrid_generation",
        )

        content = generate_scene_content(hybrid)

        require_status(
            content,
            "content_ready",
            "scene_content_generation",
        )

        package = build_scene_instructions(
            content
        )

        require_status(
            package,
            "instructions_ready",
            "scene_instruction_building",
        )

    package = improve_educational_narration(
        package,
        words_per_minute=150,
    )

    package["workflow_context"] = {
        "research_report": blueprint.get(
            "research_report"
        ),
        "audience": blueprint.get("audience"),
        "explanation_style": blueprint.get(
            "explanation_style"
        ),
        "topic_plan": plan,
        "research_grounding_verified": False,
    }

    scenes = package["scenes"]

    if len(scenes) != 6:
        raise ValueError(
            "Exactly six educational scenes are required."
        )

    for number, scene in enumerate(scenes, 1):

        if scene["scene_number"] != number:
            raise ValueError(
                "Incorrect scene sequence."
            )

        if not scene["narration"].strip():
            raise ValueError(
                f"Scene {number} has no narration."
            )

        if not scene.get("animation_instruction"):
            raise ValueError(
                f"Scene {number} has no visual instructions."
            )

    print("[SCRIPT WORKER] Six scenes validated.")

    return {
        "status": "success",
        "stage": "script",
        "topic": topic,
        "topic_plan": plan,
        "educational_package": package,
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--stage",
        required=True,
        choices=["script"],
    )

    parser.add_argument(
        "--input",
        required=True,
    )

    parser.add_argument(
        "--output",
        required=True,
    )

    args = parser.parse_args()

    output_path = Path(args.output)

    try:

        payload = json.loads(
            Path(args.input).read_text(
                encoding="utf-8"
            )
        )

        if args.stage == "script":
            result = prepare_script(payload)

    except Exception as exc:

        traceback.print_exc()

        result = {
            "status": "failed",
            "stage": args.stage,
            "error": str(exc),
            "traceback": traceback.format_exc(),
        }

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    return (
        0 if result["status"] == "success"
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())
