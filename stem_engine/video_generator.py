"""
Educational Video Generator
Connects the STEM concept engine with the animation engine.
"""

from .concept_processor import process_topic
from .scene_planner import build_scene_plan
from .validation import (
    validate_topic_result,
    validate_scene_plan,
)

from animation_engine.renderer import (
    get_renderer,
    render_concept,
)


def generate_educational_video(
    topic,
    animation_dimension="2d",
    quality="low",
):
    """
    Identify an educational concept, prepare a scene plan,
    and render its available Manim demonstration.
    """

    print("\n" + "=" * 60)
    print("EDUCATIONAL VIDEO GENERATOR")
    print("=" * 60)

    # Step 1: Identify the concept
    print("\n[1/5] Processing topic...")

    topic_result = process_topic(topic)

    if topic_result.get("status") != "matched":
        raise ValueError(
            f"Topic could not be matched: {topic_result}"
        )

    validate_topic_result(topic_result)

    concept_id = topic_result["concept_id"]

    print(f"Topic: {topic}")
    print(f"Concept ID: {concept_id}")

    # Step 2: Check renderer availability
    print("\n[2/5] Checking animation support...")

    renderer = get_renderer(concept_id)

    if renderer is None:
        raise NotImplementedError(
            f"The concept '{concept_id}' is recognized, "
            "but its animation renderer is not implemented yet."
        )

    if animation_dimension != "2d":
        raise NotImplementedError(
            "Only 2D demonstration renderers "
            "are currently implemented."
        )

    print("Animation renderer found.")

    # Step 3: Create educational scene plan
    print("\n[3/5] Creating educational scene plan...")

    scene_plan = build_scene_plan(
        topic_result,
        animation_dimension=animation_dimension,
    )

    validate_scene_plan(scene_plan)

    print("Scene plan created successfully.")

    # Step 4: Generate Manim animation
    print("\n[4/5] Rendering animation...")

    video_path = render_concept(
        concept_id,
        quality=quality,
    )

    # Step 5: Prepare output
    print("\n[5/5] Preparing output...")

    result = {
        "status": "success",
        "topic": topic,
        "concept_id": concept_id,
        "animation_dimension": animation_dimension,
        "quality": quality,
        "topic_result": topic_result,
        "scene_plan": scene_plan,
        "video_path": str(video_path),
        "output_type": "concept_demo",
    }

    print("\n" + "=" * 60)
    print("ANIMATION GENERATED SUCCESSFULLY")
    print("=" * 60)
    print(f"Video location: {video_path}")

    return result