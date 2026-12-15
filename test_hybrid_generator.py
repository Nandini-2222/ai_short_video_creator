
"""
Hybrid engine routing and deterministic tests.

No live Qwen calls are required.
"""

from unittest.mock import patch

from stem_engine.hybrid_generator import (
    select_generation_route,
    generate_hybrid_instruction,
)


passed = 0


def check(name, condition):

    global passed

    if not condition:
        raise AssertionError(f"FAILED: {name}")

    passed += 1
    print(f"PASS: {name}")


# TEST 1

result = select_generation_route("Free Fall")

check(
    "Free Fall deterministic route",
    result.get("route") == "deterministic",
)


# TEST 2

result = select_generation_route(
    "Gradient Descent"
)

check(
    "Gradient Descent deterministic route",
    result.get("route") == "deterministic",
)


# TEST 3

result = select_generation_route(
    "DNA Replication"
)

check(
    "DNA Replication AI-assisted route",
    result.get("route") == "ai_assisted",
)


# TEST 4

result = select_generation_route(
    "Closed Loop Control System"
)

check(
    "Control System AI-assisted route",
    result.get("route") == "ai_assisted",
)


# TEST 5

result = select_generation_route(
    "Free Fall from 50 metres"
)

check(
    "Customized height avoids default generator",
    result.get("route") == "ai_assisted",
)


# TEST 6

result = select_generation_route(
    "Free Fall velocity-time graph"
)

check(
    "Customized visualization uses AI-assisted route",
    result.get("route") == "ai_assisted",
)


# TEST 7

result = select_generation_route(
    "Free Fall",
    level="advanced",
)

check(
    "Advanced level uses AI-assisted route",
    result.get("route") == "ai_assisted",
)


# TEST 8

result = select_generation_route("")

check(
    "Empty topic rejected",
    result["status"] == "invalid_input",
)


# TEST 9

result = select_generation_route(
    "Free Fall",
    dimension="3d",
)

check(
    "Unsupported dimension rejected",
    result["status"] == "unsupported_dimension",
)


# TEST 10

result = select_generation_route(
    "Free Fall",
    level="unknown",
)

check(
    "Invalid education level rejected",
    result["status"] == "invalid_level",
)


# TEST 11
# Verify that deterministic generation
# does not invoke the AI-assisted generator.

with patch(
    "stem_engine.hybrid_generator."
    "generate_structured_animation_instruction"
) as mock_ai:

    result = generate_hybrid_instruction(
        "Free Fall"
    )

    check(
        "Deterministic instruction generated",
        result["status"] == "success"
        and result["component_type"] == "motion"
        and result["validation"]["valid"],
    )

    check(
        "Deterministic generation avoids AI",
        mock_ai.call_count == 0,
    )


# TEST 13

result = generate_hybrid_instruction(
    "Gradient Descent"
)

check(
    "Gradient Descent instruction validated",
    result["status"] == "success"
    and result["component_type"] == "graph"
    and result["validation"]["valid"],
)


# TEST 14
# Simulate an AI generation failure.

with patch(
    "stem_engine.hybrid_generator."
    "generate_structured_animation_instruction",
    return_value={
        "status": "unsupported_topic",
        "instruction": None,
    },
) as mock_ai:

    result = generate_hybrid_instruction(
        "DNA Replication"
    )

    check(
        "AI failure handled safely",
        result["status"] == "unsupported_topic"
        and result["instruction"] is None
        and mock_ai.call_count == 1,
    )


# TEST 15
# Verify successful AI route using
# a previously generated valid instruction fixture.

fixture = generate_hybrid_instruction(
    "Free Fall"
)["instruction"]

with patch(
    "stem_engine.hybrid_generator."
    "generate_structured_animation_instruction",
    return_value={
        "status": "success",
        "instruction": fixture,
    },
) as mock_ai:

    result = generate_hybrid_instruction(
        "Free Fall from 50 metres"
    )

    check(
        "AI-assisted routing and validation",
        result["status"] == "success"
        and result["generation_route"] == "ai_assisted"
        and result["validation"]["valid"]
        and mock_ai.call_count == 1,
    )


print(
    f"\nALL {passed} HYBRID ENGINE TESTS PASSED"
)
