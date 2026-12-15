
"""
Connect specialized educational content with
the existing six-scene educational pipeline.
"""

from copy import deepcopy

from .educational_scene_package import (
    create_scene_package,
    validate_scene_package,
    build_voice_input,
)

from .specialized_content_generator import (
    generate_specialized_content,
    validate_specialized_content,
)


SPECIALIZED_RENDER_TYPES = (
    "animated_title",
    "element_highlighting",
    "specialized_animation",
    "model_explanation",
    "result_visualization",
    "animated_summary",
)


def validate_specialized_instruction(instruction):

    if not isinstance(instruction, dict):
        raise ValueError("Invalid instruction.")

    number = instruction["scene_number"]

    if number not in range(1, 7):
        raise ValueError("Invalid scene number.")

    if instruction["render_type"] != (
        SPECIALIZED_RENDER_TYPES[number - 1]
    ):
        raise ValueError("Incorrect render type.")

    if instruction["aspect_ratio"] != "9:16":
        raise ValueError("Invalid aspect ratio.")

    config = instruction["config"]

    if not config["title"].strip():
        raise ValueError("Missing title.")

    lines = config["lines"]

    if not isinstance(lines, list) or not lines:
        raise ValueError("Missing display content.")

    if any(
        not isinstance(line, str)
        or not line.strip()
        for line in lines
    ):
        raise ValueError("Invalid display content.")

    if number == 3:

        rendering = config.get(
            "specialized_rendering"
        )

        if not isinstance(rendering, dict):
            raise ValueError(
                "Missing specialized rendering data."
            )

        if not rendering.get("engine"):
            raise ValueError("Missing engine.")

        if not rendering.get("model"):
            raise ValueError("Missing model.")

        if rendering["dimension"] not in (
            "2d", "3d"
        ):
            raise ValueError("Invalid dimension.")

        if rendering["dimension"] != (
            instruction["dimension"]
        ):
            raise ValueError("Dimension mismatch.")

    elif instruction["dimension"] != "2d":

        raise ValueError(
            "Supporting scenes must be 2D."
        )

    return True


def adapt_specialized_content(content):

    validate_specialized_content(content)

    package = create_scene_package(
        topic=content["topic"],
        subject=content["subject"],
        level=content["level"],
        dimension="2d",
        target_duration=60,
    )

    package.update({

        "generation_route":
            "specialized_deterministic",

        "source_component":
            "specialized",

        "source_instruction":
            None,

        "educational_content":
            deepcopy(content),

        "topic_plan":
            deepcopy(content["topic_plan"]),

        "requested_dimension":
            content["requested_dimension"],

        "selected_dimension":
            content["selected_dimension"],

        "specialized_engine":
            content["engine"],

        "specialized_model":
            content["model"],

        "knowledge_source":
            content["knowledge_source"],

        "additional_ai_calls": 0,

        "rendering_completed": False,

    })

    for scene, source in zip(
        package["scenes"],
        content["scenes"],
    ):

        number = scene["scene_number"]

        render_type = (
            SPECIALIZED_RENDER_TYPES[number - 1]
        )

        scene["narration"] = source["narration"]

        scene["display_content"] = deepcopy(
            source["display_content"]
        )

        scene["visual_strategy"] = (
            source["visual_strategy"]
        )

        scene["visual_dimension"] = (
            source["visual_dimension"]
        )

        scene["specialized_rendering"] = deepcopy(
            source["specialized_rendering"]
        )

        scene["narration_word_count"] = len(
            scene["narration"].split()
        )

        scene["render_type"] = render_type

        scene["component_type"] = (
            "specialized"
            if number == 3
            else None
        )

        instruction = {

            "schema_version": "1.0",

            "scene_number": number,

            "render_type": render_type,

            "dimension":
                source["visual_dimension"],

            "aspect_ratio": "9:16",

            "estimated_duration":
                scene["estimated_duration"],

            "config": {

                "title": (
                    package["topic"]
                    if number == 1
                    else scene["scene_title"]
                ),

                "lines": deepcopy(
                    source["display_content"]
                ),

                "component_instruction": None,

                "specialized_rendering": deepcopy(
                    source["specialized_rendering"]
                ),

            },

        }

        validate_specialized_instruction(
            instruction
        )

        scene["animation_instruction"] = (
            instruction
        )

        scene["instruction_validated"] = True

    package["total_narration_words"] = sum(
        scene["narration_word_count"]
        for scene in package["scenes"]
    )

    package["status"] = "instructions_ready"

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    build_voice_input(package)

    print(
        "[UNIFIED ADAPTER] Topic:",
        package["topic"],
    )

    print(
        "[UNIFIED ADAPTER] Selected dimension:",
        package["selected_dimension"],
    )

    print(
        "[UNIFIED ADAPTER] Scenes:",
        len(package["scenes"]),
    )

    print(
        "[UNIFIED ADAPTER] Status:",
        package["status"],
    )

    return package


def build_specialized_scene_package(plan):

    content = generate_specialized_content(plan)

    return adapt_specialized_content(content)
