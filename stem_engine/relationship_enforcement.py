
"""
Educational Relationship Enforcement Engine.

Combines educational relationship profiles
with deterministic graph analysis.

No AI model is required for enforcement.
"""

from .relationship_profiles import (
    select_relationship_profile,
    normalize_topic,
)

from .relationship_validator import (
    build_adjacency,
    check_bidirectional,
    analyze_relationships,
)


# ==================================================
# 1. IDENTIFY COMMUNICATING ENTITIES
# ==================================================

def resolve_communication_pairs(
    topic,
    nodes,
    communication_pairs=None,
):

    node_ids = {
        node["id"]
        for node in nodes
    }

    # Explicit pairs can be supplied for
    # any communication-related topic.

    if communication_pairs is not None:

        if (
            not isinstance(
                communication_pairs, list
            )
            or not communication_pairs
        ):

            raise ValueError(
                "Communication pairs must be "
                "a non-empty list."
            )

        pairs = []

        for pair in communication_pairs:

            if (
                not isinstance(
                    pair, (list, tuple)
                )
                or len(pair) != 2
            ):

                raise ValueError(
                    "Each communication pair "
                    "must contain two node IDs."
                )

            first, second = pair

            if (
                first not in node_ids
                or second not in node_ids
            ):

                raise ValueError(
                    "Communication pair contains "
                    "an unknown node ID."
                )

            if first == second:

                raise ValueError(
                    "Communication endpoints "
                    "must be different."
                )

            pairs.append(
                (first, second)
            )

        return {
            "pairs": pairs,
            "method": "explicit_pairs",
        }

    # Initial domain-specific endpoint resolver.
    # This is not a universal entity classifier.

    normalized_topic = normalize_topic(
        topic
    )

    if (
        " client server "
        in f" {normalized_topic} "
    ):

        clients = []

        servers = []

        for node in nodes:

            label = normalize_topic(
                node["label"]
            )

            words = set(label.split())

            is_client = bool(
                words & {"client", "clients"}
            )

            is_server = bool(
                words & {"server", "servers"}
            )

            if is_client and not is_server:

                clients.append(
                    node["id"]
                )

            elif is_server and not is_client:

                servers.append(
                    node["id"]
                )

        if clients and servers:

            return {
                "pairs": [
                    (client, server)
                    for client in clients
                    for server in servers
                ],
                "method": (
                    "client_server_role_matching"
                ),
            }

        return {
            "pairs": [],
            "method": "unresolved_roles",
        }

    # A two-node communication diagram
    # has only one possible endpoint pair.

    if len(nodes) == 2:

        return {
            "pairs": [
                (
                    nodes[0]["id"],
                    nodes[1]["id"],
                )
            ],
            "method": "two_node_network",
        }

    # Do not guess endpoints in complex
    # communication networks.

    return {
        "pairs": [],
        "method": "unresolved_roles",
    }


# ==================================================
# 2. VALIDATE EDUCATIONAL RELATIONSHIPS
# ==================================================

def validate_educational_relationships(
    topic,
    response,
    communication_pairs=None,
):

    profile = select_relationship_profile(
        topic
    )

    nodes = response["nodes"]

    connections = response["connections"]

    directed = response.get(
        "directed",
        True,
    )

    labels = {
        node["id"]: node["label"]
        for node in nodes
    }

    errors = []

    warnings = []

    completed_checks = []

    relationship_details = {}

    analysis = analyze_relationships(
        response
    )

    required_checks = profile[
        "required_checks"
    ]

    # ==============================================
    # 3. DIRECTED GRAPH REQUIREMENT
    # ==============================================

    if (
        profile["requires_directed"]
        and not directed
    ):

        errors.append({
            "field": "directed",
            "check": "directed_graph",
            "message": (
                "The selected relationship profile "
                "requires directed connections."
            ),
        })

        return {
            "status": "invalid",
            "valid": False,
            "topic": topic,
            "profile": profile,
            "errors": errors,
            "warnings": warnings,
            "completed_checks": completed_checks,
            "relationship_details": (
                relationship_details
            ),
            "analysis": analysis,
            "factual_accuracy_verified": False,
        }

    # ==============================================
    # 4. BIDIRECTIONAL COMMUNICATION
    # ==============================================

    if "bidirectional_paths" in required_checks:

        resolution = resolve_communication_pairs(
            topic,
            nodes,
            communication_pairs,
        )

        relationship_details[
            "communication_pair_resolution"
        ] = resolution

        pairs = resolution["pairs"]

        if not pairs:

            errors.append({
                "field": "nodes",
                "check": "bidirectional_paths",
                "message": (
                    "Unable to identify the required "
                    "communication endpoints. "
                    "Use clearly identifiable roles "
                    "or provide explicit endpoint pairs."
                ),
            })

        else:

            adjacency = build_adjacency(
                nodes,
                connections,
                directed=directed,
            )

            pair_results = []

            for first, second in pairs:

                result = check_bidirectional(
                    adjacency,
                    first,
                    second,
                )

                pair_results.append({
                    "first_node": first,
                    "second_node": second,
                    "first_label": labels[first],
                    "second_label": labels[second],
                    "result": result,
                })

                if not result["forward"]["reachable"]:

                    errors.append({
                        "field": "connections",
                        "check": "bidirectional_paths",
                        "message": (
                            f"Missing directed path "
                            f"from {labels[first]} "
                            f"to {labels[second]}."
                        ),
                    })

                if not result["backward"]["reachable"]:

                    errors.append({
                        "field": "connections",
                        "check": "bidirectional_paths",
                        "message": (
                            f"Missing directed return "
                            f"path from {labels[second]} "
                            f"to {labels[first]}."
                        ),
                    })

            relationship_details[
                "communication_results"
            ] = pair_results

        completed_checks.append(
            "bidirectional_paths"
        )

    # ==============================================
    # 5. ACYCLIC REQUIREMENT
    # ==============================================

    if "acyclic" in required_checks:

        if analysis["cycle_analysis"]["has_cycle"]:

            errors.append({
                "field": "connections",
                "check": "acyclic",
                "message": (
                    "This educational relationship "
                    "must not contain directed cycles."
                ),
            })

        completed_checks.append(
            "acyclic"
        )

    # ==============================================
    # 6. FORWARD LAYER REQUIREMENT
    # ==============================================

    if "forward_layers" in required_checks:

        layer_result = analysis[
            "forward_layer_analysis"
        ]

        for error in layer_result["errors"]:

            source = error["source"]

            target = error["target"]

            errors.append({
                "field": "connections",
                "check": "forward_layers",
                "message": (
                    f"Connection {labels[source]} "
                    f"to {labels[target]} must move "
                    "towards a higher layer."
                ),
            })

        completed_checks.append(
            "forward_layers"
        )

    # ==============================================
    # 7. SOURCE AND SINK REQUIREMENT
    # ==============================================

    if "source_and_sink" in required_checks:

        result = analysis[
            "source_sink_analysis"
        ]

        if not result["sources"]:

            errors.append({
                "field": "nodes",
                "check": "source_and_sink",
                "message": (
                    "The network must contain "
                    "an input or source node."
                ),
            })

        if not result["sinks"]:

            errors.append({
                "field": "nodes",
                "check": "source_and_sink",
                "message": (
                    "The network must contain "
                    "an output or sink node."
                ),
            })

        completed_checks.append(
            "source_and_sink"
        )

    # ==============================================
    # 8. ROOTED TREE REQUIREMENT
    # ==============================================

    if "rooted_tree" in required_checks:

        tree_result = analysis[
            "rooted_tree_analysis"
        ]

        for message in tree_result["errors"]:

            errors.append({
                "field": "connections",
                "check": "rooted_tree",
                "message": message,
            })

        completed_checks.append(
            "rooted_tree"
        )

    # ==============================================
    # 9. FEEDBACK CYCLE REQUIREMENT
    # ==============================================

    if "directed_cycle" in required_checks:

        if not analysis["cycle_analysis"]["has_cycle"]:

            errors.append({
                "field": "connections",
                "check": "directed_cycle",
                "message": (
                    "The feedback system must "
                    "contain a directed return cycle."
                ),
            })

        completed_checks.append(
            "directed_cycle"
        )

    # ==============================================
    # 10. GENERAL PROFILE WARNING
    # ==============================================

    if not required_checks:

        warnings.append({
            "field": "topic",
            "message": (
                "No specialized relationship "
                "requirements were identified. "
                "Subject-specific correctness "
                "has not been verified."
            ),
        })

    # Prevent future unsupported rules
    # from silently passing validation.

    for check in required_checks:

        if check not in completed_checks:

            errors.append({
                "field": "profile",
                "check": check,
                "message": (
                    f"Unsupported relationship "
                    f"requirement: {check}"
                ),
            })

    # ==============================================
    # 11. FINAL REPORT
    # ==============================================

    return {
        "status": (
            "invalid" if errors else "valid"
        ),
        "valid": not errors,
        "topic": topic,
        "profile": profile,
        "errors": errors,
        "warnings": warnings,
        "completed_checks": completed_checks,
        "relationship_details": (
            relationship_details
        ),
        "analysis": analysis,
        "factual_accuracy_verified": False,
    }
