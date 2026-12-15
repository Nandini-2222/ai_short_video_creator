
"""
Hybrid Educational Animation Instruction Generator.

Combines deterministic and AI-assisted generation
through a single interface.
"""

import re
from copy import deepcopy

from .concept_processor import process_topic

from .instruction_generator import (
    generate_animation_instruction,
    get_available_generators,
)

from .educational_content_generator import (
    generate_structured_animation_instruction,
)

from animation_engine.instructions.instruction_validator import (
    validate_instruction,
)


SUPPORTED_LEVELS = (
    "beginner",
    "intermediate",
    "advanced",
)

SUPPORTED_DIMENSIONS = ("2d",)


def normalize_topic(topic):

    return re.sub(
        r"[\W_]+",
        " ",
        topic.casefold(),
    ).strip()


def select_generation_route(
    topic,
    level="beginner",
    dimension="2d",
):

    if not isinstance(topic, str):
        return {
            "status": "invalid_input",
            "message": "Topic must be a string.",
        }

    topic = topic.strip()

    if not topic or len(topic) > 200:
        return {
            "status": "invalid_input",
            "message": (
                "Enter a topic between "
                "1 and 200 characters."
            ),
        }

    if level not in SUPPORTED_LEVELS:
        return {
            "status": "invalid_level",
            "message": "Unsupported education level.",
        }

    if dimension not in SUPPORTED_DIMENSIONS:
        return {
            "status": "unsupported_dimension",
            "message": (
                "Only 2D animation is currently supported."
            ),
        }

    topic_result = process_topic(topic)

    recognition_status = topic_result.get(
        "status"
    )

    if recognition_status == "needs_clarification":
        return {
            "status": "needs_clarification",
            "message": topic_result.get("message"),
            "topic_result": topic_result,
        }

    if recognition_status not in (
        "matched",
        "unsupported",
    ):
        return {
            "status": recognition_status,
            "topic_result": topic_result,
        }

    route = "ai_assisted"
    reason = "Topic requires generalized generation."

    if recognition_status == "matched":

        concept_id = topic_result["concept_id"]

        available = get_available_generators()

        exact_match = (
            normalize_topic(topic)
            == normalize_topic(
                topic_result["concept_name"]
            )
        )

        if (
            concept_id in available
            and exact_match
            and level == "beginner"
        ):

            route = "deterministic"

            reason = (
                "Exact registered concept with "
                "an implemented generator."
            )

        elif concept_id not in available:

            reason = (
                "Recognized concept without "
                "a deterministic generator."
            )

        else:

            reason = (
                "Additional topic requirements "
                "or education level need "
                "AI-assisted generation."
            )

    return {
        "status": "success",
        "topic": topic,
        "level": level,
        "dimension": dimension,
        "route": route,
        "reason": reason,
        "topic_result": topic_result,
    }


def generate_hybrid_instruction(
    topic,
    level="beginner",
    dimension="2d",
):

    routing = select_generation_route(
        topic=topic,
        level=level,
        dimension=dimension,
    )

    if routing["status"] != "success":

        return {
            **routing,
            "instruction": None,
        }

    topic = routing["topic"]
    route = routing["route"]

    print("[HYBRID ENGINE] Topic:", topic)
    print("[HYBRID ENGINE] Route:", route)
    print("[HYBRID ENGINE] Reason:", routing["reason"])

    try:

        if route == "deterministic":

            result = generate_animation_instruction(
                topic=topic,
                dimension=dimension,
            )

        else:

            result = (
                generate_structured_animation_instruction(
                    topic=topic,
                    level=level,
                    dimension=dimension,
                )
            )

        if result.get("status") != "success":

            return {
                "status": result.get(
                    "status",
                    "generation_failed",
                ),
                "topic": topic,
                "generation_route": route,
                "routing": routing,
                "generation_details": result,
                "instruction": None,
                "message": result.get(
                    "message",
                    "Instruction generation failed.",
                ),
            }

        instruction = deepcopy(
            result["instruction"]
        )

        metadata = instruction.setdefault(
            "metadata",
            {},
        )

        metadata.update({
            "topic": topic,
            "educational_level": level,
            "generation_route": route,
            "routing_reason": routing["reason"],
            "factual_accuracy_verified": False,
        })

        if route == "deterministic":

            metadata["generation_mode"] = (
                "deterministic"
            )

            metadata["data_source"] = (
                "python_defined_generator"
            )

            metadata.setdefault(
                "learning_objectives",
                routing["topic_result"].get(
                    "learning_objectives",
                    [],
                ),
            )

        validation = validate_instruction(
            instruction
        )

        if not validation["valid"]:

            return {
                "status": "validation_failed",
                "topic": topic,
                "generation_route": route,
                "routing": routing,
                "validation": validation,
                "instruction": None,
            }

        print(
            "[HYBRID ENGINE] Validation successful."
        )

        return {
            "status": "success",
            "topic": topic,
            "subject": metadata.get(
                "subject",
                result.get("subject"),
            ),
            "level": level,
            "dimension": dimension,
            "generation_route": route,
            "generation_mode": metadata.get(
                "generation_mode"
            ),
            "component_type": instruction[
                "component_type"
            ],
            "concept_id": routing[
                "topic_result"
            ].get("concept_id"),
            "routing": routing,
            "instruction": instruction,
            "validation": validation,
            "factual_accuracy_verified": False,
        }

    except Exception as error:

        return {
            "status": "generation_failed",
            "topic": topic,
            "generation_route": route,
            "routing": routing,
            "instruction": None,
            "message": str(error),
            "error_type": type(error).__name__,
        }
