
from stem_engine.relationship_enforcement import (
    validate_educational_relationships,
)


def run_test(name, condition):

    if not condition:

        raise AssertionError(name)

    print(f"PASS: {name}")


def make_network(
    nodes,
    edges,
    directed=True,
):

    return {
        "nodes": [
            {
                "id": node_id,
                "label": label,
                "layer": layer,
            }
            for node_id, label, layer in nodes
        ],
        "connections": [
            {
                "source": source,
                "target": target,
            }
            for source, target in edges
        ],
        "directed": directed,
    }


# ==================================================
# TEST DATA
# ==================================================

communication_nodes = [
    ("c", "Client", 0),
    ("n", "Network", 1),
    ("s", "Server", 2),
]

valid_communication = make_network(
    communication_nodes,
    [
        ("c", "n"),
        ("n", "s"),
        ("s", "n"),
        ("n", "c"),
    ],
)

invalid_communication = make_network(
    communication_nodes,
    [
        ("c", "n"),
        ("s", "n"),
    ],
)

one_way_communication = make_network(
    communication_nodes,
    [
        ("c", "n"),
        ("n", "s"),
    ],
)

flow_nodes = [
    ("a", "Input", 0),
    ("b", "Hidden", 1),
    ("c", "Output", 2),
]

valid_flow = make_network(
    flow_nodes,
    [
        ("a", "b"),
        ("b", "c"),
    ],
)

cyclic_flow = make_network(
    flow_nodes,
    [
        ("a", "b"),
        ("b", "c"),
        ("c", "a"),
    ],
)

tree_nodes = [
    ("r", "Root", 0),
    ("a", "Branch A", 1),
    ("b", "Branch B", 1),
]

valid_tree = make_network(
    tree_nodes,
    [
        ("r", "a"),
        ("r", "b"),
    ],
)


# TEST 1

result = validate_educational_relationships(
    "Client Server Architecture",
    valid_communication,
)

run_test(
    "Valid client-server communication accepted",
    result["valid"],
)


# TEST 2

result = validate_educational_relationships(
    "Client Server Architecture",
    invalid_communication,
)

run_test(
    "Disconnected communication paths rejected",
    not result["valid"]
    and len(result["errors"]) == 2,
)


# TEST 3

result = validate_educational_relationships(
    "Client Server Architecture",
    one_way_communication,
)

run_test(
    "Missing return path detected",
    not result["valid"]
    and len(result["errors"]) == 1,
)


# TEST 4

result = validate_educational_relationships(
    "Feedforward Neural Network",
    valid_flow,
)

run_test(
    "Valid feedforward network accepted",
    result["valid"],
)


# TEST 5

result = validate_educational_relationships(
    "Feedforward Neural Network",
    cyclic_flow,
)

run_test(
    "Cyclic feedforward network rejected",
    not result["valid"],
)


# TEST 6

backward_flow = make_network(
    flow_nodes,
    [
        ("c", "b"),
        ("b", "a"),
    ],
)

result = validate_educational_relationships(
    "Feedforward Neural Network",
    backward_flow,
)

run_test(
    "Backward layer connections rejected",
    not result["valid"]
    and any(
        error["check"] == "forward_layers"
        for error in result["errors"]
    ),
)


# TEST 7

result = validate_educational_relationships(
    "Decision Tree",
    valid_tree,
)

run_test(
    "Valid decision tree accepted",
    result["valid"],
)


# TEST 8

invalid_tree = make_network(
    tree_nodes,
    [
        ("r", "a"),
        ("r", "b"),
        ("a", "b"),
    ],
)

result = validate_educational_relationships(
    "Decision Tree",
    invalid_tree,
)

run_test(
    "Multiple-parent tree rejected",
    not result["valid"],
)


# TEST 9

result = validate_educational_relationships(
    "Directed Acyclic Graph",
    valid_flow,
)

run_test(
    "Valid dependency DAG accepted",
    result["valid"],
)


# TEST 10

result = validate_educational_relationships(
    "Directed Acyclic Graph",
    cyclic_flow,
)

run_test(
    "Circular dependency rejected",
    not result["valid"],
)


# TEST 11

result = validate_educational_relationships(
    "Closed Loop Control System",
    cyclic_flow,
)

run_test(
    "Feedback cycle accepted",
    result["valid"],
)


# TEST 12

result = validate_educational_relationships(
    "Closed Loop Control System",
    valid_flow,
)

run_test(
    "Missing feedback cycle rejected",
    not result["valid"],
)


# TEST 13

undirected = make_network(
    communication_nodes,
    [
        ("c", "n"),
        ("n", "s"),
    ],
    directed=False,
)

result = validate_educational_relationships(
    "Client Server Architecture",
    undirected,
)

run_test(
    "Required directed graph enforced",
    not result["valid"],
)


# TEST 14

result = validate_educational_relationships(
    "Food Web",
    valid_flow,
)

run_test(
    "General profile avoids unsupported rules",
    result["valid"]
    and len(result["warnings"]) > 0,
)


# TEST 15

result = validate_educational_relationships(
    "Two-way Communication",
    valid_communication,
    communication_pairs=[
        ("c", "s")
    ],
)

run_test(
    "Explicit communication endpoints supported",
    result["valid"],
)


# TEST 16

result = validate_educational_relationships(
    "Two-way Communication",
    valid_communication,
)

run_test(
    "Unresolved communication endpoints detected",
    not result["valid"],
)


# TEST 17

result = validate_educational_relationships(
    "Client Server Architecture",
    valid_communication,
)

run_test(
    "Factual verification is not falsely claimed",
    result["factual_accuracy_verified"] is False,
)


print(
    "\nALL 17 RELATIONSHIP ENFORCEMENT TESTS PASSED"
)
