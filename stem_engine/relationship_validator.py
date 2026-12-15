
"""
Educational Relationship Validation Engine.

Reusable graph algorithms for analyzing
educational network relationships.

All graph analysis is performed by Python.
"""

from collections import deque


# ==================================================
# 1. BUILD GRAPH REPRESENTATION
# ==================================================

def build_adjacency(
    nodes,
    connections,
    directed=True,
):

    adjacency = {
        node["id"]: set()
        for node in nodes
    }

    if len(adjacency) != len(nodes):

        raise ValueError(
            "Duplicate node IDs."
        )

    for connection in connections:

        source = connection["source"]
        target = connection["target"]

        if (
            source not in adjacency
            or target not in adjacency
        ):

            raise ValueError(
                f"Unknown connection endpoint: "
                f"{source} -> {target}"
            )

        adjacency[source].add(target)

        if not directed:

            adjacency[target].add(source)

    return adjacency


# ==================================================
# 2. BREADTH-FIRST SEARCH
# ==================================================

def find_path(
    adjacency,
    source,
    target,
):

    if (
        source not in adjacency
        or target not in adjacency
    ):

        raise ValueError(
            "Source or target node does not exist."
        )

    queue = deque([
        (source, [source])
    ])

    visited = {source}

    while queue:

        current, path = queue.popleft()

        if current == target:

            return path

        for neighbor in sorted(
            adjacency[current]
        ):

            if neighbor not in visited:

                visited.add(neighbor)

                queue.append((
                    neighbor,
                    path + [neighbor],
                ))

    return None


# ==================================================
# 3. DIRECTIONAL REACHABILITY
# ==================================================

def check_reachability(
    adjacency,
    source,
    target,
):

    path = find_path(
        adjacency,
        source,
        target,
    )

    return {
        "source": source,
        "target": target,
        "reachable": path is not None,
        "path": path,
        "hop_count": (
            len(path) - 1
            if path is not None
            else None
        ),
    }


# ==================================================
# 4. BIDIRECTIONAL COMMUNICATION
# ==================================================

def check_bidirectional(
    adjacency,
    first_node,
    second_node,
):

    forward = check_reachability(
        adjacency,
        first_node,
        second_node,
    )

    backward = check_reachability(
        adjacency,
        second_node,
        first_node,
    )

    return {
        "valid": (
            forward["reachable"]
            and backward["reachable"]
        ),
        "forward": forward,
        "backward": backward,
    }


# ==================================================
# 5. NODE DEGREE ANALYSIS
# ==================================================

def calculate_degrees(adjacency):

    in_degree = {
        node_id: 0
        for node_id in adjacency
    }

    out_degree = {
        node_id: len(neighbors)
        for node_id, neighbors
        in adjacency.items()
    }

    for neighbors in adjacency.values():

        for target in neighbors:

            in_degree[target] += 1

    return {
        "in_degree": in_degree,
        "out_degree": out_degree,
    }


# ==================================================
# 6. SOURCE AND SINK DETECTION
# ==================================================

def identify_sources_and_sinks(
    adjacency,
):

    degrees = calculate_degrees(
        adjacency
    )

    sources = [
        node_id
        for node_id in adjacency
        if (
            degrees["in_degree"][node_id] == 0
            and degrees["out_degree"][node_id] > 0
        )
    ]

    sinks = [
        node_id
        for node_id in adjacency
        if (
            degrees["out_degree"][node_id] == 0
            and degrees["in_degree"][node_id] > 0
        )
    ]

    return {
        "sources": sources,
        "sinks": sinks,
        "degrees": degrees,
    }


# ==================================================
# 7. DIRECTED CYCLE DETECTION
# ==================================================

def detect_directed_cycle(
    adjacency,
):

    degrees = calculate_degrees(
        adjacency
    )

    in_degree = degrees["in_degree"]

    queue = deque(
        node_id
        for node_id, degree
        in in_degree.items()
        if degree == 0
    )

    processed = 0

    topological_order = []

    while queue:

        current = queue.popleft()

        processed += 1

        topological_order.append(current)

        for neighbor in sorted(
            adjacency[current]
        ):

            in_degree[neighbor] -= 1

            if in_degree[neighbor] == 0:

                queue.append(neighbor)

    has_cycle = (
        processed != len(adjacency)
    )

    return {
        "has_cycle": has_cycle,
        "topological_order": (
            None
            if has_cycle
            else topological_order
        ),
    }


# ==================================================
# 8. FORWARD LAYER VALIDATION
# ==================================================

def validate_forward_layers(
    nodes,
    connections,
):

    layers = {
        node["id"]: node["layer"]
        for node in nodes
    }

    errors = []

    for connection in connections:

        source = connection["source"]
        target = connection["target"]

        if layers[target] <= layers[source]:

            errors.append({
                "source": source,
                "target": target,
                "message": (
                    f"Connection {source} -> {target} "
                    "does not move to a higher layer."
                ),
            })

    return {
        "valid": not errors,
        "errors": errors,
    }


# ==================================================
# 9. ROOTED TREE VALIDATION
# ==================================================

def validate_rooted_tree(
    adjacency,
):

    errors = []

    degrees = calculate_degrees(
        adjacency
    )

    roots = [
        node_id
        for node_id, degree
        in degrees["in_degree"].items()
        if degree == 0
    ]

    cycle = detect_directed_cycle(
        adjacency
    )

    if cycle["has_cycle"]:

        errors.append(
            "A rooted tree cannot contain cycles."
        )

    if len(roots) != 1:

        errors.append(
            "A rooted tree must have exactly one root."
        )

    for node_id, degree in (
        degrees["in_degree"].items()
    ):

        if degree > 1:

            errors.append(
                f"Node {node_id} has multiple parents."
            )

    if len(roots) == 1:

        root = roots[0]

        for node_id in adjacency:

            if find_path(
                adjacency,
                root,
                node_id,
            ) is None:

                errors.append(
                    f"Node {node_id} is not reachable "
                    "from the root."
                )

    return {
        "valid": not errors,
        "roots": roots,
        "errors": errors,
    }


# ==================================================
# 10. GENERAL RELATIONSHIP ANALYSIS
# ==================================================

def analyze_relationships(response):

    nodes = response["nodes"]

    connections = response["connections"]

    directed = response.get(
        "directed",
        True,
    )

    adjacency = build_adjacency(
        nodes,
        connections,
        directed=directed,
    )

    reachability = {}

    for source in adjacency:

        reachability[source] = [
            target
            for target in adjacency
            if (
                source != target
                and find_path(
                    adjacency,
                    source,
                    target,
                ) is not None
            )
        ]

    strongly_connected = all(
        len(targets) == len(adjacency) - 1
        for targets in reachability.values()
    )

    return {
        "status": "success",
        "directed": directed,
        "node_count": len(nodes),
        "connection_count": len(connections),
        "reachability": reachability,
        "strongly_connected": (
            strongly_connected
            if directed
            else None
        ),
        "connected": (
            strongly_connected
            if not directed
            else None
        ),
        "source_sink_analysis": (
            identify_sources_and_sinks(adjacency)
            if directed
            else None
        ),
        "cycle_analysis": (
            detect_directed_cycle(adjacency)
            if directed
            else None
        ),
        "forward_layer_analysis": (
            validate_forward_layers(
                nodes,
                connections,
            )
            if directed
            else None
        ),
        "rooted_tree_analysis": (
            validate_rooted_tree(adjacency)
            if directed
            else None
        ),
        "factual_accuracy_verified": False,
    }
