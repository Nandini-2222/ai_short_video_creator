
from stem_engine.relationship_validator import (
    build_adjacency,
    find_path,
    check_reachability,
    check_bidirectional,
    detect_directed_cycle,
    identify_sources_and_sinks,
    validate_forward_layers,
    validate_rooted_tree,
    analyze_relationships,
)


def run_test(name, condition):

    if not condition:

        raise AssertionError(name)

    print(f"PASS: {name}")


nodes = [
    {"id": "a", "label": "A", "layer": 0},
    {"id": "b", "label": "B", "layer": 1},
    {"id": "c", "label": "C", "layer": 2},
]

connections = [
    {"source": "a", "target": "b"},
    {"source": "b", "target": "c"},
]

graph = build_adjacency(
    nodes,
    connections,
    directed=True,
)


# TEST 1

run_test(
    "Adjacency graph created",
    graph["a"] == {"b"},
)


# TEST 2

run_test(
    "Shortest path calculated",
    find_path(graph, "a", "c")
    == ["a", "b", "c"],
)


# TEST 3

run_test(
    "Forward reachability detected",
    check_reachability(
        graph, "a", "c"
    )["reachable"],
)


# TEST 4

run_test(
    "Invalid reverse path rejected",
    not check_reachability(
        graph, "c", "a"
    )["reachable"],
)


# TEST 5

run_test(
    "Incomplete two-way communication detected",
    not check_bidirectional(
        graph, "a", "c"
    )["valid"],
)


# TEST 6

bidirectional_edges = connections + [
    {"source": "b", "target": "a"},
    {"source": "c", "target": "b"},
]

bidirectional_graph = build_adjacency(
    nodes,
    bidirectional_edges,
)

run_test(
    "Valid two-way communication accepted",
    check_bidirectional(
        bidirectional_graph,
        "a",
        "c",
    )["valid"],
)


# TEST 7

run_test(
    "Acyclic graph detected",
    not detect_directed_cycle(
        graph
    )["has_cycle"],
)


# TEST 8

run_test(
    "Directed cycle detected",
    detect_directed_cycle(
        bidirectional_graph
    )["has_cycle"],
)


# TEST 9

source_sink = identify_sources_and_sinks(
    graph
)

run_test(
    "Source and sink identified",
    source_sink["sources"] == ["a"]
    and source_sink["sinks"] == ["c"],
)


# TEST 10

run_test(
    "Forward layers accepted",
    validate_forward_layers(
        nodes,
        connections,
    )["valid"],
)


# TEST 11

run_test(
    "Backward layer connection detected",
    not validate_forward_layers(
        nodes,
        bidirectional_edges,
    )["valid"],
)


# TEST 12

run_test(
    "Valid rooted tree accepted",
    validate_rooted_tree(
        graph
    )["valid"],
)


# TEST 13

run_test(
    "Cyclic tree rejected",
    not validate_rooted_tree(
        bidirectional_graph
    )["valid"],
)


# TEST 14

undirected_graph = build_adjacency(
    nodes,
    connections,
    directed=False,
)

run_test(
    "Undirected reachability supported",
    check_bidirectional(
        undirected_graph,
        "a",
        "c",
    )["valid"],
)


# TEST 15

analysis = analyze_relationships({
    "nodes": nodes,
    "connections": connections,
    "directed": True,
})

run_test(
    "Complete relationship analysis successful",
    analysis["status"] == "success"
    and analysis["node_count"] == 3
    and analysis["reachability"]["a"]
    == ["b", "c"],
)


print(
    "\nALL 15 RELATIONSHIP VALIDATION TESTS PASSED"
)
