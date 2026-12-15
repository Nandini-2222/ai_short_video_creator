
"""
Reusable Network Animation Component.

Supports educational network visualizations,
branching structures and animated signal flow.
"""

import numpy as np

import textwrap

from animation_engine.timing_manager import (
    AnimationTimingManager,
)

from manim import (
    Text,
    VGroup,
    Circle,
    RoundedRectangle,
    Arrow,
    Line,
    Dot,
    FadeIn,
    FadeOut,
    Create,
    Write,
    Indicate,
    MoveAlongPath,
    linear,
    config as manim_config,
    BLUE,
    GREEN,
    YELLOW,
    WHITE,
    RED,
    ORANGE,
    PURPLE,
    UP,
    DOWN,
    RIGHT,
    LEFT,
)

from .base_component import BaseAnimationComponent


class NetworkComponent(BaseAnimationComponent):

    component_type = "network"

    supported_dimensions = ("2d",)

    COLORS = {
        "blue": BLUE,
        "green": GREEN,
        "yellow": YELLOW,
        "white": WHITE,
        "red": RED,
        "orange": ORANGE,
        "purple": PURPLE,
    }

    # =========================================
    # 1. Validate network configuration
    # =========================================

    def validate_config(self):

        self.require_fields("nodes", "connections")

        nodes = self.config["nodes"]

        connections = self.config["connections"]

        if not isinstance(nodes, list):

            raise TypeError("Nodes must be a list.")

        if not 2 <= len(nodes) <= 30:

            raise ValueError(
                "A network must contain between "
                "2 and 30 nodes."
            )

        if not isinstance(connections, list):

            raise TypeError(
                "Connections must be a list."
            )

        if not 1 <= len(connections) <= 100:

            raise ValueError(
                "A network must contain between "
                "1 and 100 connections."
            )

        self.title = self.config.get(
            "title", "Educational Network"
        )

        if not isinstance(self.title, str) or not self.title.strip():

            raise ValueError(
                "Title must be a non-empty string."
            )

        self.layout = self.config.get(
            "layout", "horizontal"
        )

        if self.layout not in (
            "horizontal",
            "vertical",
            "custom",
        ):

            raise ValueError(
                "Layout must be horizontal, "
                "vertical or custom."
            )

        self.directed = self.config.get(
            "directed", True
        )

        self.animate_flow = self.config.get(
            "animate_flow", True
        )

        self.show_labels = self.config.get(
            "show_labels", True
        )

        for name in (
            "directed",
            "animate_flow",
            "show_labels",
        ):

            if not isinstance(
                getattr(self, name), bool
            ):

                raise TypeError(
                    f"{name} must be True or False."
                )

        self.duration = self.get_duration()

        self.nodes = []

        self.connections = []

        node_ids = set()

        # Validate individual nodes

        for node in nodes:

            if not isinstance(node, dict):

                raise TypeError(
                    "Each node must be a dictionary."
                )

            node_id = node.get("id")

            if not isinstance(node_id, str) or not node_id.strip():

                raise ValueError(
                    "Every node requires a valid ID."
                )

            if node_id in node_ids:

                raise ValueError(
                    f"Duplicate node ID: {node_id}"
                )

            node_ids.add(node_id)

            label = node.get("label", node_id)

            if not isinstance(label, str) or len(label) > 60:

                raise ValueError(
                    "Node label must be a string "
                    "with at most 60 characters."
                )

            color = node.get("color", "blue")

            if color not in self.COLORS:

                raise ValueError(
                    f"Unsupported node color: {color}"
                )

            shape = node.get("shape", "circle")

            if shape not in (
                "circle",
                "rectangle",
            ):

                raise ValueError(
                    "Node shape must be circle "
                    "or rectangle."
                )

            layer = node.get("layer", 0)

            if (
                isinstance(layer, bool)
                or not isinstance(layer, int)
                or layer < 0
            ):

                raise ValueError(
                    "Node layer must be a "
                    "non-negative integer."
                )

            position = node.get("position")

            if self.layout == "custom":

                if (
                    not isinstance(position, (list, tuple))
                    or len(position) != 2
                ):

                    raise ValueError(
                        "Custom layout requires "
                        "[x, y] for every node."
                    )

                for value in position:

                    self.validate_number(
                        "Node coordinate", value
                    )

            self.nodes.append({
                "id": node_id,
                "label": label,
                "color": color,
                "shape": shape,
                "layer": layer,
                "position": position,
            })

        # Validate network connections

        edge_ids = set()

        for connection in connections:

            if not isinstance(connection, dict):

                raise TypeError(
                    "Each connection must be "
                    "a dictionary."
                )

            source = connection.get("source")

            target = connection.get("target")

            if (
                not isinstance(source, str)
                or not isinstance(target, str)
                or source not in node_ids
                or target not in node_ids
            ):

                raise ValueError(
                    f"Invalid connection: "
                    f"{source} -> {target}"
                )

            if source == target:

                raise ValueError(
                    "Self-connections are not "
                    "supported yet."
                )

            edge_id = (
                (source, target)
                if self.directed
                else tuple(sorted((source, target)))
            )

            if edge_id in edge_ids:

                raise ValueError(
                    f"Duplicate connection: "
                    f"{source} -> {target}"
                )

            edge_ids.add(edge_id)

            label = connection.get("label", "")

            if not isinstance(label, str) or len(label) > 40:

                raise ValueError(
                    "Connection label must be a "
                    "string of at most 40 characters."
                )

            color = connection.get(
                "color", "white"
            )

            if color not in self.COLORS:

                raise ValueError(
                    f"Unsupported connection color: {color}"
                )

            weight = connection.get("weight")

            if weight is not None:

                self.validate_number(
                    "Connection weight", weight
                )

            self.connections.append({
                "source": source,
                "target": target,
                "label": label,
                "color": color,
                "weight": weight,
            })

        # Validate optional signal path

        self.signal_path = self.config.get(
            "signal_path", []
        )

        if not isinstance(self.signal_path, list):

            raise TypeError(
                "Signal path must be a list."
            )

        if self.signal_path:

            if len(self.signal_path) < 2:

                raise ValueError(
                    "Signal path requires at least "
                    "two nodes."
                )

            for node_id in self.signal_path:

                if (
                    not isinstance(node_id, str)
                    or node_id not in node_ids
                ):

                    raise ValueError(
                        f"Unknown signal node: {node_id}"
                    )

            for source, target in zip(
                self.signal_path,
                self.signal_path[1:],
            ):

                edge_id = (
                    (source, target)
                    if self.directed
                    else tuple(sorted((source, target)))
                )

                if edge_id not in edge_ids:

                    raise ValueError(
                        f"No connection exists between "
                        f"{source} and {target}."
                    )

        return True

    # =========================================
    # 2. Create individual network node
    # =========================================
    
    def create_node(self, node):

        import textwrap

        color = self.COLORS[node["color"]]

        label_text = node["label"]

        wrapped_label = textwrap.fill(
            label_text,
            width=18,
            break_long_words=True,
            break_on_hyphens=False,
        )

        label = Text(
            wrapped_label,
            font_size=30,
            color=WHITE,
            line_spacing=0.8,
        )

        # Preserve circles for short labels.
        # Use larger cards for long labels.

        if (
            node["shape"] == "circle"
            and len(label_text) <= 3
        ):

            radius = max(
                0.50,
                label.width / 2 + 0.15,
                label.height / 2 + 0.15,
            )

            shape = Circle(
                radius=radius,
                color=color,
                stroke_width=3,
                fill_color=color,
                fill_opacity=0.25,
            )

        else:

            box_width = max(
                1.8,
                label.width + 0.45,
            )

            box_height = max(
                0.85,
                label.height + 0.35,
            )

            shape = RoundedRectangle(
                width=box_width,
                height=box_height,
                corner_radius=0.15,
                color=color,
                stroke_width=3,
                fill_color=color,
                fill_opacity=0.25,
            )

        label.move_to(
            shape.get_center()
        )

        return VGroup(
            shape,
            label,
        )

    # =========================================
    # 3. Calculate automatic node positions
    # =========================================

    
    def create_network_layout(self):

        node_objects = {
            node["id"]: self.create_node(node)
            for node in self.nodes
        }

        frame_width = manim_config.frame_width

        frame_height = manim_config.frame_height

        portrait = frame_height > frame_width

        effective_layout = self.layout

        if portrait and self.layout == "horizontal":

            effective_layout = "vertical"

        # Preserve custom node positions.

        if self.layout == "custom":

            for node in self.nodes:

                x, y = node["position"]

                node_objects[node["id"]].move_to(
                    np.array([x, y, 0])
                )

        else:

            layers = {}

            for node in self.nodes:

                layers.setdefault(
                    node["layer"],
                    [],
                ).append(node["id"])

            layer_groups = []

            for layer_number in sorted(layers):

                layer_group = VGroup(
                    *[
                        node_objects[node_id]
                        for node_id
                        in layers[layer_number]
                    ]
                )

                if effective_layout == "horizontal":

                    layer_group.arrange(
                        DOWN,
                        buff=0.65,
                    )

                else:

                    layer_group.arrange(
                        RIGHT,
                        buff=0.65,
                    )

                layer_groups.append(
                    layer_group
                )

            network_layout = VGroup(
                *layer_groups
            )

            if effective_layout == "horizontal":

                network_layout.arrange(
                    RIGHT,
                    buff=1.6,
                )

            else:

                network_layout.arrange(
                    DOWN,
                    buff=1.2,
                )

        all_nodes = VGroup(
            *node_objects.values()
        )

        max_width = frame_width * 0.86

        max_height = frame_height * 0.72

        scale_factor = min(
            1.0,
            max_width / all_nodes.width,
            max_height / all_nodes.height,
        )

        if scale_factor < 0.65:

            print(
                "[NETWORK WARNING] "
                "Network is too dense. "
                "Node readability may be reduced."
            )

        all_nodes.scale(
            scale_factor
        )

        all_nodes.move_to(
            DOWN * frame_height * 0.04
        )

        return node_objects, all_nodes


    # =========================================
    # 4. Create connections and edge labels
    # =========================================

    

    def route_network_connection(
        self, source, target, node_objects
    ):

        import heapq
        import itertools
        import numpy as np

        clearance = 0.14

        source_shape = node_objects[source][0]
        target_shape = node_objects[target][0]

        direction = (
            target_shape.get_center()
            - source_shape.get_center()
        )

        direction /= np.linalg.norm(direction)

        start = source_shape.get_boundary_point(direction)
        end = target_shape.get_boundary_point(-direction)

        def bounds(obj, padding=0):

            return (
                obj.get_left()[0] - padding,
                obj.get_right()[0] + padding,
                obj.get_bottom()[1] - padding,
                obj.get_top()[1] + padding,
            )

        obstacles = [
            bounds(obj, clearance)
            for key, obj in node_objects.items()
            if key not in (source, target)
        ]

        def intersects(a, b, rect):

            xmin, xmax, ymin, ymax = rect

            low, high = 0.0, 1.0

            for axis, lower, upper in (
                (0, xmin, xmax),
                (1, ymin, ymax),
            ):

                delta = b[axis] - a[axis]

                if abs(delta) < 1e-9:

                    if not lower <= a[axis] <= upper:
                        return False

                else:

                    t1 = (lower - a[axis]) / delta
                    t2 = (upper - a[axis]) / delta

                    low = max(low, min(t1, t2))
                    high = min(high, max(t1, t2))

                    if low > high:
                        return False

            return True

        def clear(a, b, rectangles):

            return not any(
                intersects(a, b, rect)
                for rect in rectangles
            )

        if clear(start, end, obstacles):
            return [start, end]

        # Use the sides of nodes as connection ports.

        def ports(shape):

            directions = [
                np.array([1., 0., 0.]),
                np.array([-1., 0., 0.]),
                np.array([0., 1., 0.]),
                np.array([0., -1., 0.]),
            ]

            return [
                (
                    shape.get_boundary_point(d),
                    shape.get_boundary_point(d)
                    + d * (clearance + 0.04),
                )
                for d in directions
            ]

        all_obstacles = [
            bounds(obj, clearance)
            for obj in node_objects.values()
        ]

        half_width = manim_config.frame_width / 2 - 0.08
        half_height = manim_config.frame_height / 2 - 0.08

        def inside_frame(point):

            return (
                abs(point[0]) <= half_width
                and abs(point[1]) <= half_height
            )

        best_path = None
        best_cost = float("inf")

        source_obstacles = [
            bounds(obj, clearance)
            for key, obj in node_objects.items()
            if key != source
        ]

        target_obstacles = [
            bounds(obj, clearance)
            for key, obj in node_objects.items()
            if key != target
        ]

        for (s, s_out), (t, t_out) in itertools.product(
            ports(source_shape),
            ports(target_shape),
        ):

            if not clear(s, s_out, source_obstacles):
                continue

            if not clear(t_out, t, target_obstacles):
                continue

            points = [s_out, t_out]

            # Generate candidate waypoints around obstacles.

            for xmin, xmax, ymin, ymax in all_obstacles:

                margin = 0.025

                for x, y in itertools.product(
                    [xmin - margin, xmax + margin],
                    [ymin - margin, ymax + margin],
                ):

                    points.append(np.array([x, y, 0.]))

            if not all(
                inside_frame(p) for p in points[:2]
            ):
                continue

            points = points[:2] + [
                p for p in points[2:]
                if inside_frame(p)
            ]

            graph = [[] for _ in points]

            for i, j in itertools.combinations(
                range(len(points)), 2
            ):

                if clear(
                    points[i],
                    points[j],
                    all_obstacles,
                ):

                    distance = float(
                        np.linalg.norm(points[i] - points[j])
                    )

                    graph[i].append((j, distance))
                    graph[j].append((i, distance))

            queue = [(0.0, 0, [0])]
            visited = set()

            while queue:

                cost, index, indices = heapq.heappop(queue)

                if index in visited:
                    continue

                visited.add(index)

                if index == 1:

                    if cost < best_cost:

                        best_cost = cost

                        best_path = (
                            [s]
                            + [points[i] for i in indices]
                            + [t]
                        )

                    break

                for neighbor, distance in graph[index]:

                    if neighbor not in visited:

                        heapq.heappush(
                            queue,
                            (
                                cost + distance,
                                neighbor,
                                indices + [neighbor],
                            ),
                        )

        if best_path is None:

            raise ValueError(
                f"No collision-free route: {source} -> {target}"
            )

        print(
            "[NETWORK ROUTING] Obstacle avoided:",
            source, "->", target,
        )

        return best_path

    def create_connections(self, node_objects):

        from manim import CurvedArrow

        edge_objects = {}

        edges = VGroup()

        labels = VGroup()

        connection_pairs = {
            (
                connection["source"],
                connection["target"],
            )
            for connection in self.connections
        }

        for connection in self.connections:

            source = connection["source"]

            target = connection["target"]

            source_shape = node_objects[source][0]

            target_shape = node_objects[target][0]

            direction = (
                target_shape.get_center()
                - source_shape.get_center()
            )

            distance = np.linalg.norm(
                direction
            )

            if distance < 0.001:

                raise ValueError(
                    "Connected nodes cannot "
                    "occupy the same position."
                )

            unit_direction = (
                direction / distance
            )

            perpendicular = np.array([
                -unit_direction[1],
                unit_direction[0],
                0,
            ])

            start = source_shape.get_boundary_point(
                unit_direction
            )

            end = target_shape.get_boundary_point(
                -unit_direction
            )

            color = self.COLORS[
                connection["color"]
            ]

            bidirectional = (
                self.directed
                and (target, source)
                in connection_pairs
            )

            if bidirectional:

                offset = min(
                    0.22,
                    source_shape.height * 0.18,
                    target_shape.height * 0.18,
                )

                start = (
                    source_shape.get_boundary_point(
                        unit_direction
                        + perpendicular * 0.25
                    )
                )

                end = (
                    target_shape.get_boundary_point(
                        -unit_direction
                        + perpendicular * 0.25
                    )
                )

                edge = CurvedArrow(
                    start_point=start,
                    end_point=end,
                    angle=-0.35,
                    color=color,
                    stroke_width=2.5,
                    tip_length=0.15,
                )

            elif self.directed:

                edge = Arrow(
                    start,
                    end,
                    buff=0.06,
                    color=color,
                    stroke_width=2.5,
                    max_tip_length_to_length_ratio=0.10,
                )

            else:

                edge = Line(
                    start,
                    end,
                    color=color,
                    stroke_width=2.5,
                )

            # Check the connection against unrelated nodes.

            route_points = self.route_network_connection(
                source,
                target,
                node_objects,
            )

            if len(route_points) > 2:

                from manim import VMobject, TipableVMobject

                if self.directed:

                    edge = TipableVMobject(
                        color=color,
                        stroke_width=2.5,
                    )

                    edge.set_points_as_corners(route_points)

                    edge.add_tip(tip_length=0.12)

                else:

                    edge = VMobject(
                        color=color,
                        stroke_width=2.5,
                    )

                    edge.set_points_as_corners(route_points)

            edge_objects[
                (source, target)
            ] = edge

            edges.add(edge)

            label_text = connection["label"]

            if (
                not label_text
                and connection["weight"] is not None
            ):

                label_text = str(
                    connection["weight"]
                )

            if self.show_labels and label_text:

                import textwrap

                edge_label = Text(
                    textwrap.fill(
                        label_text,
                        width=18,
                    ),
                    font_size=22,
                    color=YELLOW,
                )

                available_width = max(
                    0.6,
                    np.linalg.norm(end - start) * 0.8,
                )

                if edge_label.width > available_width:

                    edge_label.scale_to_fit_width(
                        available_width
                    )

                label_position = (
                    edge.point_from_proportion(0.5)
                    + perpendicular * 0.25
                )

                edge_label.move_to(
                    label_position
                )

                labels.add(
                    edge_label
                )

        return edge_objects, edges, labels

    # =========================================
    # 5. Animate signal transmission
    # =========================================

    
    def animate_signals(
        self,
        scene,
        node_objects,
        edge_objects,
        total_duration=None,
    ):

        if self.signal_path:

            transmission_steps = list(
                zip(
                    self.signal_path,
                    self.signal_path[1:],
                )
            )

        else:

            transmission_steps = [
                (
                    connection["source"],
                    connection["target"],
                )
                for connection in self.connections
            ]

        if not transmission_steps:
            return

        # Preserve the original behavior for
        # callers without a total timing budget.
        if total_duration is None:

            step_duration = max(
                0.15,
                self.duration / len(transmission_steps),
            )

            for source, target in transmission_steps:

                edge = edge_objects.get((source, target))
                reverse = False

                if edge is None and not self.directed:
                    edge = edge_objects.get((target, source))
                    reverse = True

                if edge is None:
                    raise ValueError("Signal connection missing.")

                path = edge.copy()

                if reverse:
                    path.reverse_points()

                marker = Dot(
                    radius=0.075,
                    color=YELLOW,
                )

                marker.move_to(path.get_start())

                scene.play(
                    Indicate(
                        node_objects[source],
                        color=YELLOW,
                    ),
                    run_time=0.25,
                )

                scene.add(marker)

                scene.play(
                    MoveAlongPath(marker, path),
                    run_time=step_duration,
                    rate_func=linear,
                )

                scene.remove(marker)

                scene.play(
                    Indicate(
                        node_objects[target],
                        color=GREEN,
                    ),
                    run_time=0.25,
                )

            return

        # Group compatible forward connections
        # so signals can move simultaneously.
        layers = {
            node["id"]: node["layer"]
            for node in self.nodes
        }

        forward_only = all(
            layers[target] > layers[source]
            for source, target in transmission_steps
        )

        if not self.signal_path and forward_only:

            grouped = {}

            for source, target in transmission_steps:

                layer = layers[source]

                grouped.setdefault(layer, []).append(
                    (source, target)
                )

            batches = [
                grouped[layer]
                for layer in sorted(grouped)
            ]

        else:

            batches = [
                [step]
                for step in transmission_steps
            ]

        timing = AnimationTimingManager(
            total_duration,
            fps=manim_config.frame_rate,
            reserve_frames=0,
        )

        durations = timing.allocate({
            f"batch_{i}": 1
            for i in range(len(batches))
        })

        for i, batch in enumerate(batches):

            markers = []
            animations = []

            for source, target in batch:

                edge = edge_objects.get((source, target))
                reverse = False

                if edge is None and not self.directed:
                    edge = edge_objects.get((target, source))
                    reverse = True

                if edge is None:
                    raise ValueError("Signal connection missing.")

                path = edge.copy()

                if reverse:
                    path.reverse_points()

                marker = Dot(
                    radius=0.075,
                    color=YELLOW,
                )

                marker.move_to(path.get_start())
                marker.set_z_index(5)

                markers.append(marker)

                animations.append(
                    MoveAlongPath(
                        marker,
                        path,
                        rate_func=linear,
                    )
                )

            scene.add(*markers)

            scene.play(
                *animations,
                run_time=durations[f"batch_{i}"],
            )

            scene.remove(*markers)


    # =========================================
    # 6. Render complete network
    # =========================================

    
    def render(self, scene):

        portrait = (
            manim_config.frame_height
            > manim_config.frame_width
        )

        safe_width = (
            manim_config.frame_width * 0.82
        )

        title = Text(
            textwrap.fill(
                self.title,
                width=24 if portrait else 60,
            ),
            font_size=30 if portrait else 34,
            color=BLUE,
        )

        if title.width > safe_width:
            title.scale_to_fit_width(safe_width)

        title.to_edge(UP, buff=0.4)

        node_objects, all_nodes = (
            self.create_network_layout()
        )

        if portrait:

            max_height = min(
                4.6,
                title.get_bottom()[1]
                + manim_config.frame_height / 2
                - 1.0,
            )

            scale_factor = min(
                1.0,
                safe_width / all_nodes.width,
                max_height / all_nodes.height,
            )

            all_nodes.scale(scale_factor)

            all_nodes.move_to(DOWN * 0.35)

        edge_objects, edges, labels = (
            self.create_connections(node_objects)
        )

        # Fit nodes, arrows and edge labels together.
        network = VGroup(
            all_nodes,
            edges,
            labels,
        )

        if portrait:

            if network.width > safe_width:
                network.scale_to_fit_width(safe_width)

            if network.height > max_height:
                network.scale_to_fit_height(max_height)

            network.move_to(DOWN * 0.35)

            if network.get_top()[1] > title.get_bottom()[1] - 0.3:

                network.shift(
                    DOWN * (
                        network.get_top()[1]
                        - title.get_bottom()[1]
                        + 0.3
                    )
                )

        edges.set_z_index(0)
        all_nodes.set_z_index(1)
        labels.set_z_index(2)

        budget = self.config.get("total_duration")

        if budget is not None:

            weights = {
                "title": 1,
                "nodes": 1,
                "edges": 1.5,
                "signals": 4,
                "hold": 1,
            }

            if len(labels) > 0:
                weights["labels"] = 0.5

            manager = AnimationTimingManager(
                budget,
                fps=manim_config.frame_rate,
            )

            timings = manager.allocate(weights)

        else:

            timings = {
                "title": 0.7,
                "nodes": 0.8,
                "edges": 1.0,
                "labels": 0.5,
                "signals": self.duration,
                "hold": 0.5,
            }

        scene.play(
            Write(title),
            run_time=timings["title"],
        )

        scene.play(
            FadeIn(all_nodes),
            run_time=timings["nodes"],
        )

        scene.play(
            Create(edges),
            run_time=timings["edges"],
        )

        if len(labels) > 0:

            scene.play(
                FadeIn(labels),
                run_time=timings["labels"],
            )

        if self.animate_flow:

            self.animate_signals(
                scene,
                node_objects,
                edge_objects,
                total_duration=(
                    timings["signals"]
                    if budget is not None
                    else None
                ),
            )

        else:

            scene.wait(timings["signals"])

        scene.wait(timings["hold"])

        return {
            "title": title,
            "nodes": all_nodes,
            "connections": edges,
            "labels": labels,
            "metadata": self.get_metadata(),
        }
