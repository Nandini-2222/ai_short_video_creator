
from copy import deepcopy

from stem_engine.network_semantic_validator import (
    validate_network_semantics,
)


valid_network = {
    "title": "Client Server Architecture",
    "nodes": [
        {
            "id": "client",
            "label": "Client",
            "layer": 0,
        },
        {
            "id": "server",
            "label": "Server",
            "layer": 1,
        },
    ],
    "connections": [
        {
            "source": "client",
            "target": "server",
        },
        {
            "source": "server",
            "target": "client",
        },
    ],
    "directed": True,
    "learning_takeaways": [
        "The client sends a request.",
        "The server returns a response.",
    ],
}


def run_test(name, condition):

    if not condition:
        raise AssertionError(name)

    print(f"PASS: {name}")


# TEST 1: Valid network

result = validate_network_semantics(
    valid_network
)

run_test(
    "Valid network accepted",
    result["valid"],
)


# TEST 2: Duplicate labels

duplicate = deepcopy(valid_network)

duplicate["nodes"][1]["label"] = "Client"

result = validate_network_semantics(
    duplicate
)

run_test(
    "Duplicate labels detected",
    not result["valid"],
)


# TEST 3: Case-insensitive duplicate detection

duplicate["nodes"][1]["label"] = " CLIENT "

result = validate_network_semantics(
    duplicate
)

run_test(
    "Normalized duplicate labels detected",
    not result["valid"],
)


# TEST 4: Isolated node

isolated = deepcopy(valid_network)

isolated["nodes"].append({
    "id": "network",
    "label": "Network",
    "layer": 2,
})

result = validate_network_semantics(
    isolated
)

run_test(
    "Isolated node detected",
    not result["valid"]
    and result["metrics"]["isolated_node_count"] == 1,
)


# TEST 5: Legitimate multiple clients

multiple = deepcopy(valid_network)

multiple["nodes"][0]["label"] = "Client 1"

multiple["nodes"].append({
    "id": "client2",
    "label": "Client 2",
    "layer": 0,
})

multiple["connections"].append({
    "source": "client2",
    "target": "server",
})

result = validate_network_semantics(
    multiple
)

run_test(
    "Multiple distinct clients accepted",
    result["valid"],
)


# TEST 6: Network complexity warning

complex_network = {
    "nodes": [
        {
            "id": f"n{i}",
            "label": f"Entity {i}",
            "layer": i,
        }
        for i in range(8)
    ],
    "connections": [
        {
            "source": f"n{i}",
            "target": f"n{i + 1}",
        }
        for i in range(7)
    ],
}

result = validate_network_semantics(
    complex_network,
    level="beginner",
)

run_test(
    "Beginner complexity warning generated",
    result["valid"]
    and len(result["warnings"]) > 0,
)


# TEST 7: Advanced educational level

result = validate_network_semantics(
    complex_network,
    level="advanced",
)

run_test(
    "Advanced network complexity accepted",
    result["valid"]
    and not result["warnings"],
)


# TEST 8: Empty node label

empty = deepcopy(valid_network)

empty["nodes"][0]["label"] = "   "

result = validate_network_semantics(empty)

run_test(
    "Empty node label rejected",
    not result["valid"],
)


# TEST 9: Connectivity metrics

result = validate_network_semantics(
    valid_network
)

run_test(
    "Connectivity metrics calculated correctly",
    result["metrics"]["connected_group_count"] == 1
    and result["metrics"]["node_count"] == 2
    and result["metrics"]["connection_count"] == 2,
)


# TEST 10: Bidirectional communication

run_test(
    "Bidirectional communication accepted",
    result["valid"],
)


print("\nALL 10 NETWORK SEMANTIC TESTS PASSED")
