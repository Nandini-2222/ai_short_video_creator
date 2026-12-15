
"""
Unified Educational Topic Planner.

Connects automatic dimension routing with
existing deterministic and generalized
educational generation capabilities.
"""

from copy import deepcopy

from animation_engine.dimension_router import (
    select_dimension_route,
)

from .instruction_generator import (
    get_available_generators,
)


SUPPORTED_LEVELS = (
    "beginner",
    "intermediate",
    "advanced",
)


# Existing deterministic instruction generators
# that can support specialized animation models.

DETERMINISTIC_MODEL_MAPPING = {

    ("physics", "free_fall"):
        "free_fall",

    ("physics", "projectile_motion"):
        "projectile_motion",

    ("machine_learning", "neural_network"):
        "neural_network",

    ("stem_3d", "projectile"):
        "projectile_motion",

}


# Subject mapping for specialized engines.

ENGINE_SUBJECTS = {

    "physics":
        "Physics",

    "molecular_structure":
        "Chemistry",

    "chemical_interaction":
        "Chemistry",

    "machine_learning":
        "Artificial Intelligence and Machine Learning",

}


ENGINEERING_SUBJECTS = {

    "client_server":
        "Computer Science",

    "electrical_circuit":
        "Electrical and Electronics Engineering",

    "gear_transmission":
        "Mechanical Engineering",

}


THREE_D_SUBJECTS = {

    "water":
        "Chemistry",

    "methane":
        "Chemistry",

    "gradient_descent":
        "Artificial Intelligence and Machine Learning",

    "projectile":
        "Physics",

}


def resolve_specialized_subject(
    engine,
    model,
):

    if engine == "stem_3d":

        return THREE_D_SUBJECTS[model]

    if engine == "engineering":

        return ENGINEERING_SUBJECTS[model]

    return ENGINE_SUBJECTS[engine]


def create_unified_topic_plan(
    topic,
    level="beginner",
    dimension="auto",
):

    if not isinstance(topic, str):

        raise ValueError(
            "Topic must be a string."
        )

    topic = topic.strip()

    if not topic or len(topic) > 200:

        raise ValueError(
            "Topic must contain 1 to 200 characters."
        )

    if level not in SUPPORTED_LEVELS:

        raise ValueError(
            "Unsupported educational level."
        )

    routing = select_dimension_route(
        topic=topic,
        dimension=dimension,
    )

    if routing["status"] != "dimension_route_ready":

        raise RuntimeError(
            "Dimension routing failed."
        )

    engine = routing["engine"]

    model = routing["model"]

    route_type = routing["route_type"]

    specialized = route_type in (
        "specialized_2d",
        "specialized_3d",
    )

    subject = None

    generator_id = None

    content_strategy = "existing_hybrid"

    renderer_strategy = "existing_generalized"

    reason = routing["reason"]

    selected_dimension = routing[
        "selected_dimension"
    ]

    fallback_used = routing[
        "fallback_used"
    ]

    # Existing specialized renderers currently
    # represent beginner-level demonstrations.
    # Preserve higher-level content requirements.

    if specialized and level != "beginner":

        specialized = False

        route_type = "generalized_2d"

        engine = "existing_hybrid_pipeline"

        model = None

        selected_dimension = "2d"

        fallback_used = (
            routing["fallback_used"]
            or routing["selected_dimension"] == "3d"
        )

        reason = (
            "Higher educational level requires "
            "generalized content planning."
        )

    if specialized:

        subject = resolve_specialized_subject(
            engine,
            model,
        )

        renderer_strategy = route_type

        candidate = DETERMINISTIC_MODEL_MAPPING.get(
            (engine, model)
        )

        available = get_available_generators()

        if candidate in available:

            generator_id = candidate

            content_strategy = (
                "existing_deterministic"
            )

        else:

            content_strategy = (
                "specialized_structured"
            )

    plan = {

        "status": "unified_topic_plan_ready",

        "topic": topic,

        "level": level,

        "subject": subject,

        "requested_dimension":
            routing["requested_dimension"],

        "selected_dimension":
            selected_dimension,

        "instruction_dimension": "2d",

        "route_type": route_type,

        "engine": engine,

        "model": model,

        "specialized": specialized,

        "content_strategy":
            content_strategy,

        "renderer_strategy":
            renderer_strategy,

        "deterministic_generator_id":
            generator_id,

        "scene_count": 6,

        "mechanism_scene_number": 3,

        "fallback_used": fallback_used,

        "reason": reason,

        "routing": deepcopy(routing),

        "additional_ai_calls": 0,

        "content_generated": False,

        "rendering_completed": False,

    }

    print(
        "[UNIFIED PLANNER] Topic:",
        topic,
    )

    print(
        "[UNIFIED PLANNER] Dimension:",
        selected_dimension,
    )

    print(
        "[UNIFIED PLANNER] Engine:",
        engine,
    )

    print(
        "[UNIFIED PLANNER] Model:",
        model,
    )

    print(
        "[UNIFIED PLANNER] Content strategy:",
        content_strategy,
    )

    return plan
