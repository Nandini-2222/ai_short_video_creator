
"""
Tests for relationship-aware component selection.

These tests do not call Qwen or render videos.
"""

from stem_engine.topic_understanding import (
    get_profile_aware_selection,
    resolve_component,
)


def run_test(name, condition):

    if not condition:
        raise AssertionError(
            f"FAILED: {name}"
        )

    print(f"PASS: {name}")


# TEST 1: Client Server Architecture

result = get_profile_aware_selection(
    "Client Server Architecture"
)

run_test(
    "Client-server selects network",
    result is not None
    and result["selected_component"] == "network"
    and result["visualization_requirement"]
    == "signal_transmission",
)


# TEST 2: Feedforward Neural Network

result = get_profile_aware_selection(
    "Feedforward Neural Network"
)

run_test(
    "Feedforward network selects information flow",
    result is not None
    and result["visualization_requirement"]
    == "information_flow",
)


# TEST 3: Decision Tree

result = get_profile_aware_selection(
    "Decision Tree Classification"
)

run_test(
    "Decision tree selects hierarchical structure",
    result is not None
    and result["visualization_requirement"]
    == "hierarchical_structure",
)


# TEST 4: Dependency graph

result = get_profile_aware_selection(
    "Directed Acyclic Graph"
)

run_test(
    "Dependency graph selects network",
    result is not None
    and result["selected_component"] == "network",
)


# TEST 5: Feedback system

result = get_profile_aware_selection(
    "Closed Loop Control System"
)

run_test(
    "Control system selects feedback network",
    result is not None
    and result["selected_component"] == "network"
    and result["visualization_requirement"]
    == "signal_transmission",
)


# TEST 6: General network fallback

run_test(
    "Food web preserves existing selection",
    get_profile_aware_selection("Food Web") is None,
)


# TEST 7: Mathematics fallback

run_test(
    "Sine wave preserves existing selection",
    get_profile_aware_selection("Sine Wave") is None,
)


# TEST 8: Motion fallback

run_test(
    "Pendulum preserves existing selection",
    get_profile_aware_selection(
        "Movement of a Simple Pendulum"
    ) is None,
)


# TEST 9: Process fallback

run_test(
    "DNA replication preserves existing selection",
    get_profile_aware_selection(
        "DNA Replication"
    ) is None,
)


# TEST 10: Explicit graph request

run_test(
    "Explicit control system graph is not overridden",
    get_profile_aware_selection(
        "Step response graph of Closed Loop Control System"
    ) is None,
)


# TEST 11: Explicit loss curve

run_test(
    "Explicit neural network loss curve is not overridden",
    get_profile_aware_selection(
        "Feedforward Neural Network training loss curve"
    ) is None,
)


# TEST 12: Unsupported dimension

run_test(
    "Unsupported 3D selection is not overridden",
    get_profile_aware_selection(
        "Client Server Architecture",
        dimension="3d",
    ) is None,
)


# TEST 13: Empty topic

run_test(
    "Empty topic handled safely",
    get_profile_aware_selection("") is None,
)


# TEST 14: Incorrect AI classification

result = resolve_component(
    topic="Closed Loop Control System",
    classification={
        "subject": "Mathematics",
        "visualization_requirement": (
            "mathematical_function"
        ),
    },
    dimension="2d",
)

run_test(
    "Incorrect AI graph recommendation corrected",
    result["status"] == "success"
    and result["selected_component"] == "network"
    and result["ai_suggested_component"] == "graph"
    and result["visualization_requirement"]
    == "signal_transmission",
)


# TEST 15: Decision tree selection conflict

result = resolve_component(
    topic="Decision Tree Classification",
    classification={
        "subject": "Machine Learning",
        "visualization_requirement": (
            "sequential_process"
        ),
    },
    dimension="2d",
)

run_test(
    "Decision tree selection conflict resolved",
    result["status"] == "success"
    and result["selected_component"] == "network",
)


print(
    "\nALL 15 PROFILE-AWARE SELECTION TESTS PASSED"
)
