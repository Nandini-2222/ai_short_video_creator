
from stem_engine.relationship_profiles import (
    select_relationship_profile,
    get_available_profiles,
    get_relationship_profile,
)


def test_profile(topic, expected):

    result = select_relationship_profile(
        topic
    )

    actual = result["selected_profile"]

    assert actual == expected, (
        f"{topic}: expected {expected}, "
        f"received {actual}"
    )

    print(
        f"PASS: {topic} -> {actual}"
    )


# TEST 1

test_profile(
    "Client Server Architecture",
    "bidirectional_communication",
)


# TEST 2

test_profile(
    "Two-way communication",
    "bidirectional_communication",
)


# TEST 3

test_profile(
    "Feedforward Neural Network",
    "forward_flow",
)


# TEST 4

test_profile(
    "Data Pipeline",
    "forward_flow",
)


# TEST 5

test_profile(
    "Decision Tree Classification",
    "hierarchical_tree",
)


# TEST 6

test_profile(
    "Binary Tree",
    "hierarchical_tree",
)


# TEST 7

test_profile(
    "Directed Acyclic Graph",
    "dependency_graph",
)


# TEST 8

test_profile(
    "Closed Loop Control System",
    "feedback_system",
)


# TEST 9

test_profile(
    "Negative Feedback Loop",
    "feedback_system",
)


# TEST 10

test_profile(
    "Food Web",
    "general_network",
)


# TEST 11

test_profile(
    "Recurrent Neural Network",
    "general_network",
)


# TEST 12

test_profile(
    "Client-Server Architecture",
    "bidirectional_communication",
)


# TEST 13

result = select_relationship_profile(
    "Decision Tree and Data Pipeline"
)

assert (
    result["selected_profile"]
    == "general_network"
)

assert (
    result["selection_method"]
    == "ambiguous_fallback"
)

print(
    "PASS: Ambiguous topic handled safely"
)


# TEST 14

assert len(
    get_available_profiles()
) == 6

print(
    "PASS: All six profiles registered"
)


# TEST 15

profile = get_relationship_profile(
    "hierarchical_tree"
)

profile["required_checks"].clear()

original = get_relationship_profile(
    "hierarchical_tree"
)

assert (
    original["required_checks"]
    == ["rooted_tree"]
)

print(
    "PASS: Registry protected from modification"
)


print(
    "\nALL 15 RELATIONSHIP PROFILE TESTS PASSED"
)
