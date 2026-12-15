
import json

from unittest.mock import patch

from stem_engine.educational_content_generator import (
    request_structured_content,
    build_component_prompt,
)


# ==================================================
# 1. TEST NETWORK DATA
# ==================================================

TOPIC = "Client Server Architecture"

NODES = [
    {
        "id": "client",
        "label": "Client",
        "layer": 0,
    },
    {
        "id": "network",
        "label": "Network",
        "layer": 1,
    },
    {
        "id": "server",
        "label": "Server",
        "layer": 2,
    },
]


def make_network(edges):

    return {
        "title": TOPIC,
        "nodes": NODES,
        "connections": [
            {
                "source": source,
                "target": target,
            }
            for source, target in edges
        ],
        "directed": True,
        "learning_takeaways": [
            "The client sends a request.",
            "The server returns a response.",
        ],
    }


INVALID_NETWORK = make_network([
    ("client", "network"),
    ("server", "network"),
])


ONE_WAY_NETWORK = make_network([
    ("client", "network"),
    ("network", "server"),
])


VALID_NETWORK = make_network([
    ("client", "network"),
    ("network", "server"),
    ("server", "network"),
    ("network", "client"),
])


PROMPT = build_component_prompt(
    topic=TOPIC,
    subject="Computer Science",
    component_type="network",
    level="beginner",
)


def generate_test_content():

    return request_structured_content(
        prompt=PROMPT,
        component_type="network",
        level="beginner",
        topic=TOPIC,
    )


# ==================================================
# TEST 1: INVALID -> VALID
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    side_effect=[
        json.dumps(INVALID_NETWORK),
        json.dumps(VALID_NETWORK),
    ],
) as mock_ai:

    result = generate_test_content()

    assert result == VALID_NETWORK

    assert mock_ai.call_count == 2

    print(
        "\nPASS: Invalid network corrected "
        "on second attempt\n"
    )


# ==================================================
# TEST 2: INVALID -> INVALID -> VALID
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    side_effect=[
        json.dumps(INVALID_NETWORK),
        json.dumps(ONE_WAY_NETWORK),
        json.dumps(VALID_NETWORK),
    ],
) as mock_ai:

    result = generate_test_content()

    assert result == VALID_NETWORK

    assert mock_ai.call_count == 3

    print(
        "\nPASS: Multiple relationship "
        "correction attempts supported\n"
    )


# ==================================================
# TEST 3: ALL THREE ATTEMPTS INVALID
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    side_effect=[
        json.dumps(INVALID_NETWORK),
        json.dumps(INVALID_NETWORK),
        json.dumps(INVALID_NETWORK),
    ],
) as mock_ai:

    try:

        generate_test_content()

    except ValueError as error:

        assert "3 attempts" in str(error)

        assert mock_ai.call_count == 3

        assert "Missing directed path" in str(error)

        print(
            "\nPASS: Invalid generation safely "
            "terminated after three attempts\n"
        )

    else:

        raise AssertionError(
            "Invalid network was incorrectly accepted."
        )


# ==================================================
# TEST 4: VALID FIRST ATTEMPT
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    return_value=json.dumps(VALID_NETWORK),
) as mock_ai:

    result = generate_test_content()

    assert result == VALID_NETWORK

    assert mock_ai.call_count == 1

    print(
        "\nPASS: Valid first response accepted "
        "without unnecessary retries\n"
    )


# ==================================================
# TEST 5: CORRECTION PROMPT CONTAINS ACTUAL ERRORS
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    side_effect=[
        json.dumps(INVALID_NETWORK),
        json.dumps(VALID_NETWORK),
    ],
) as mock_ai:

    generate_test_content()

    correction_prompt = (
        mock_ai.call_args_list[1].kwargs["prompt"]
    )

    assert (
        "Missing directed path from Client to Server."
        in correction_prompt
    )

    assert (
        "Missing directed return path from Server to Client."
        in correction_prompt
    )

    assert (
        "bidirectional_communication"
        in correction_prompt
    )

    print(
        "\nPASS: Correction prompt contains "
        "Python-generated relationship errors\n"
    )


# ==================================================
# TEST 6: PROFILE GUIDANCE IN INITIAL PROMPT
# ==================================================

assert (
    "EDUCATIONAL RELATIONSHIP REQUIREMENTS"
    in PROMPT
)

assert (
    "bidirectional_communication"
    in PROMPT
)

assert (
    "bidirectional_paths"
    in PROMPT
)

print(
    "PASS: Initial prompt contains "
    "educational relationship requirements"
)


# ==================================================
# TEST 7: PROCESS COMPONENT REGRESSION
# ==================================================

process_content = {
    "title": "Water Cycle",
    "stages": [
        {
            "label": "Evaporation",
            "description": (
                "Water changes into water vapour."
            ),
        },
        {
            "label": "Condensation",
            "description": (
                "Water vapour forms liquid droplets."
            ),
        },
    ],
    "learning_takeaways": [
        "Water changes between physical states.",
        "Condensation forms liquid droplets.",
    ],
}


with patch(
    "stem_engine.educational_content_generator.generate_local",
    return_value=json.dumps(process_content),
) as mock_ai:

    result = request_structured_content(
        prompt="Explain the water cycle.",
        component_type="process",
        level="beginner",
    )

    assert result == process_content

    assert mock_ai.call_count == 1

    print(
        "PASS: Process component remains compatible"
    )


# ==================================================
# TEST 8: GENERAL NETWORK FALLBACK
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
    return_value=json.dumps(VALID_NETWORK),
) as mock_ai:

    result = request_structured_content(
        prompt="Test general network validation.",
        component_type="network",
        topic="General Concept Map",
        level="beginner",
    )

    assert result == VALID_NETWORK

    assert mock_ai.call_count == 1

    print(
        "PASS: General network fallback remains compatible"
    )


# ==================================================
# TEST 9: MISSING TOPIC REJECTED
# ==================================================

with patch(
    "stem_engine.educational_content_generator.generate_local",
) as mock_ai:

    try:

        request_structured_content(
            prompt="Generate a network.",
            component_type="network",
        )

    except ValueError as error:

        assert "topic is required" in str(error)

        assert mock_ai.call_count == 0

        print(
            "PASS: Missing network topic rejected "
            "before AI generation"
        )

    else:

        raise AssertionError(
            "Missing topic was incorrectly accepted."
        )


print(
    "\nALL 9 RELATIONSHIP CORRECTION TESTS PASSED"
)
