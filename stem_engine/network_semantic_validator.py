
"""
Network Semantic Validator.

Checks educational network quality beyond
basic JSON schema validation.

No AI model is required for these checks.
"""

import re
from collections import Counter, defaultdict


# ==================================================
# 1. NETWORK QUALITY SETTINGS
# ==================================================

QUALITY_LIMITS = {
    "beginner": {
        "recommended_nodes": 6,
        "recommended_connections": 10,
        "recommended_layer_size": 4,
    },
    "intermediate": {
        "recommended_nodes": 8,
        "recommended_connections": 16,
        "recommended_layer_size": 5,
    },
    "advanced": {
        "recommended_nodes": 10,
        "recommended_connections": 20,
        "recommended_layer_size": 6,
    },
}


# ==================================================
# 2. NORMALIZE LABELS
# ==================================================

def normalize_label(label):

    label = str(label).casefold().strip()

    label = re.sub(
        r"[\W_]+",
        " ",
        label,
    )

    return " ".join(label.split())


# ==================================================
# 3. FIND CONNECTED GROUPS
# ==================================================

def find_connected_groups(nodes, connections):

    adjacency = {
        node["id"]: set()
        for node in nodes
    }

    for connection in connections:

        source = connection["source"]
        target = connection["target"]

        if (
            source in adjacency
            and target in adjacency
        ):

            adjacency[source].add(target)
            adjacency[target].add(source)

    visited = set()
    groups = []

    for node_id in adjacency:

        if node_id in visited:
            continue

        stack = [node_id]
        group = []

        while stack:

            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)
            group.append(current)

            stack.extend(
                adjacency[current] - visited
            )

        groups.append(sorted(group))

    return groups, adjacency


# ==================================================
# 4. MAIN NETWORK QUALITY VALIDATOR
# ==================================================

def validate_network_semantics(
    response,
    level="beginner",
):

    if level not in QUALITY_LIMITS:

        raise ValueError(
            f"Unsupported educational level: {level}"
        )

    nodes = response["nodes"]
    connections = response["connections"]

    limits = QUALITY_LIMITS[level]

    errors = []
    warnings = []

    # ==============================================
    # A. Empty labels and identifiers
    # ==============================================

    for node in nodes:

        if not node["id"].strip():

            errors.append({
                "field": "nodes",
                "message": "Node ID cannot be empty.",
            })

        if not normalize_label(node["label"]):

            errors.append({
                "field": "nodes",
                "message": (
                    f"Node {node['id']} must have "
                    "a meaningful label."
                ),
            })

    # ==============================================
    # B. Ambiguous duplicate labels
    # ==============================================

    label_groups = defaultdict(list)

    for node in nodes:

        normalized = normalize_label(
            node["label"]
        )

        label_groups[normalized].append(
            node["id"]
        )

    for label, node_ids in label_groups.items():

        if label and len(node_ids) > 1:

            errors.append({
                "field": "nodes",
                "message": (
                    f"Ambiguous duplicate label '{label}' "
                    f"used by nodes {node_ids}. "
                    "Use distinct labels for separate "
                    "entities, such as Client 1 and "
                    "Client 2, when both are necessary."
                ),
            })

    # ==============================================
    # C. Network connectivity
    # ==============================================

    groups, adjacency = find_connected_groups(
        nodes,
        connections,
    )

    isolated_nodes = []

    for node in nodes:

        if not adjacency[node["id"]]:

            isolated_nodes.append(
                node["id"]
            )

            errors.append({
                "field": "connections",
                "message": (
                    f"Node '{node['label']}' "
                    "has no connections. Connect it "
                    "meaningfully or remove it if "
                    "it is unnecessary."
                ),
            })

    if len(groups) > 1:

        warnings.append({
            "field": "connections",
            "message": (
                f"Network contains {len(groups)} "
                "separate connected groups. "
                "Verify that the separation is "
                "educationally intentional."
            ),
        })

    # ==============================================
    # D. Network complexity
    # ==============================================

    if len(nodes) > limits["recommended_nodes"]:

        warnings.append({
            "field": "nodes",
            "message": (
                f"{level.title()} visualization has "
                f"{len(nodes)} nodes. Recommended "
                f"maximum is "
                f"{limits['recommended_nodes']}. "
                "Simplify unnecessary entities."
            ),
        })

    if (
        len(connections)
        > limits["recommended_connections"]
    ):

        warnings.append({
            "field": "connections",
            "message": (
                "Network has too many connections "
                "for comfortable visualization."
            ),
        })

    # ==============================================
    # E. Layer arrangement
    # ==============================================

    layer_counts = Counter(
        node["layer"]
        for node in nodes
    )

    for layer, count in layer_counts.items():

        if count > limits["recommended_layer_size"]:

            warnings.append({
                "field": "nodes.layer",
                "message": (
                    f"Layer {layer} contains {count} "
                    "nodes and may appear congested."
                ),
            })

    if len(layer_counts) == 1:

        warnings.append({
            "field": "nodes.layer",
            "message": (
                "All nodes occupy the same layer. "
                "Check whether this layout clearly "
                "represents the network."
            ),
        })

    # ==============================================
    # F. Potential edge congestion
    # ==============================================

    degree_counts = Counter()

    for connection in connections:

        degree_counts[connection["source"]] += 1
        degree_counts[connection["target"]] += 1

    crowded_nodes = [
        node_id
        for node_id, degree in degree_counts.items()
        if degree > 6
    ]

    if crowded_nodes:

        warnings.append({
            "field": "connections",
            "message": (
                f"Nodes {crowded_nodes} have many "
                "connections. Arrow congestion "
                "may occur."
            ),
        })

    # ==============================================
    # G. Validation report
    # ==============================================

    return {
        "status": (
            "invalid" if errors else "valid"
        ),
        "valid": not errors,
        "educational_level": level,
        "errors": errors,
        "warnings": warnings,
        "metrics": {
            "node_count": len(nodes),
            "connection_count": len(connections),
            "unique_label_count": len(label_groups),
            "isolated_node_count": len(isolated_nodes),
            "isolated_nodes": isolated_nodes,
            "connected_group_count": len(groups),
            "layer_count": len(layer_counts),
            "nodes_per_layer": dict(layer_counts),
            "crowded_nodes": crowded_nodes,
        },
        "factual_accuracy_verified": False,
    }
