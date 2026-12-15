
"""
Generate deterministic six-scene educational
content using the specialized knowledge registry.
"""

from copy import deepcopy

from .specialized_knowledge import (
    get_specialized_profile,
)


SCENE_ROLES = (
    "Introduction",
    "Core Components",
    "Working Mechanism",
    "Mathematical or Logical Model",
    "Worked Example or Application",
    "Summary",
)


VISUAL_STRATEGIES = (
    "topic_introduction",
    "component_highlighting",
    "specialized_animation",
    "model_explanation",
    "example_visualization",
    "concept_summary",
)


def join_sentences(items):

    sentences = []

    for item in items:

        item = str(item).strip()

        if item:

            sentences.append(
                item.rstrip(".!?") + "."
            )

    return " ".join(sentences)


def generate_specialized_content(plan):

    if plan.get("status") != (
        "unified_topic_plan_ready"
    ):

        raise ValueError(
            "A valid unified topic plan is required."
        )

    if not plan.get("specialized"):

        raise ValueError(
            "Topic requires the generalized pipeline."
        )

    engine = plan["engine"]
    model = plan["model"]

    profile = get_specialized_profile(
        engine,
        model,
    )

    narrations = [

        profile["introduction"]
        + " Let us understand its main components "
        "and how the underlying concept works.",

        "The main components are "
        + ", ".join(profile["components"])
        + ". Each component contributes to the model.",

        profile["mechanism"],

        "The underlying model can be explained "
        "using the following relationships. "
        + join_sentences(profile["model"]),

        "Consider this example. "
        + join_sentences(profile["example"]),

        "To summarize, "
        + join_sentences(profile["summary"]),

    ]

    display_content = [

        [profile["title"], plan["subject"]],

        profile["components"],

        [profile["mechanism"]],

        profile["model"],

        profile["example"],

        profile["summary"],

    ]

    scenes = []

    for index in range(6):

        narration = narrations[index]

        scene = {

            "scene_number": index + 1,

            "title": SCENE_ROLES[index],

            "narration": narration,

            "display_content": deepcopy(
                display_content[index]
            ),

            "visual_strategy":
                VISUAL_STRATEGIES[index],

            "narration_word_count":
                len(narration.split()),

            "visual_dimension": (
                plan["selected_dimension"]
                if index == 2
                else "2d"
            ),

            "specialized_rendering": (
                {
                    "engine": engine,
                    "model": model,
                    "dimension":
                        plan["selected_dimension"],
                }
                if index == 2
                else None
            ),

        }

        scenes.append(scene)

    result = {

        "status": "specialized_content_ready",

        "topic": plan["topic"],

        "subject": plan["subject"],

        "level": plan["level"],

        "engine": engine,

        "model": model,

        "requested_dimension":
            plan["requested_dimension"],

        "selected_dimension":
            plan["selected_dimension"],

        "scene_count": 6,

        "scenes": scenes,

        "topic_plan": deepcopy(plan),

        "knowledge_source":
            "structured_stem_knowledge",

        "total_narration_words": sum(
            scene["narration_word_count"]
            for scene in scenes
        ),

        "additional_ai_calls": 0,

        "factual_accuracy_verified": False,

        "rendering_completed": False,

    }

    validate_specialized_content(result)

    print(
        "[SPECIALIZED CONTENT] Topic:",
        result["topic"],
    )

    print(
        "[SPECIALIZED CONTENT] Engine:",
        engine,
    )

    print(
        "[SPECIALIZED CONTENT] Model:",
        model,
    )

    print(
        "[SPECIALIZED CONTENT] Scenes:",
        len(scenes),
    )

    print(
        "[SPECIALIZED CONTENT] Words:",
        result["total_narration_words"],
    )

    return result


def validate_specialized_content(package):

    if package.get("status") != (
        "specialized_content_ready"
    ):

        raise ValueError("Invalid content status.")

    scenes = package["scenes"]

    if len(scenes) != 6:

        raise ValueError(
            "Exactly six scenes are required."
        )

    for index, scene in enumerate(scenes, start=1):

        if scene["scene_number"] != index:

            raise ValueError(
                "Invalid scene order."
            )

        if not scene["narration"].strip():

            raise ValueError(
                "Scene narration is missing."
            )

        if not scene["display_content"]:

            raise ValueError(
                "Scene display content is missing."
            )

        if index == 3:

            if not scene["specialized_rendering"]:

                raise ValueError(
                    "Specialized mechanism is missing."
                )

            if scene["visual_dimension"] != (
                package["selected_dimension"]
            ):

                raise ValueError(
                    "Mechanism dimension mismatch."
                )

        else:

            if scene["visual_dimension"] != "2d":

                raise ValueError(
                    "Supporting scenes must be 2D."
                )

    return True
