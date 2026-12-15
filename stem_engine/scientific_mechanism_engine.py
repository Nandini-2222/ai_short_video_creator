"""Reusable computational mechanisms for STEM animation."""

import math
import heapq


def finite(value):

    if isinstance(value, bool):
        raise ValueError("Boolean value rejected")

    if not isinstance(value, (int, float)):
        raise ValueError("Numeric value required")

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    return float(value)


def weighted_graph(nodes, edges, source):

    if not 2 <= len(nodes) <= 30:
        raise ValueError("Invalid node count")

    if len(set(nodes)) != len(nodes):
        raise ValueError("Duplicate nodes")

    if source not in nodes:
        raise ValueError("Unknown source")

    edges = list(edges)
    adjacency = {n: [] for n in nodes}

    for a, b, weight in edges:

        weight = finite(weight)

        if a not in adjacency or b not in adjacency:
            raise ValueError("Unknown node")

        if weight < 0:
            raise ValueError("Negative edge weight")

        adjacency[a].append((b, weight))

    distances = {n: math.inf for n in nodes}
    distances[source] = 0.0

    previous = {}
    queue = [(0.0, source)]
    visited = set()
    timeline = []

    def snapshot():

        return {
            n: d if math.isfinite(d) else None
            for n, d in distances.items()
        }

    while queue:

        distance, current = heapq.heappop(queue)

        if current in visited:
            continue

        visited.add(current)

        timeline.append({
            "event": "visit",
            "node": current,
            "distances": snapshot()
        })

        for target, weight in adjacency[current]:

            candidate = distance + weight

            if not math.isfinite(candidate):
                raise ValueError("Distance overflow")

            if candidate < distances[target]:

                distances[target] = candidate
                previous[target] = current

                heapq.heappush(
                    queue, (candidate, target)
                )

                timeline.append({
                    "event": "relax",
                    "source": current,
                    "target": target,
                    "new_distance": candidate,
                    "distances": snapshot()
                })

    return {
        "mechanism": "weighted_graph",
        "nodes": list(nodes),
        "edges": [list(edge) for edge in edges],
        "source": source,
        "distances": snapshot(),
        "previous": previous,
        "timeline": timeline
    }


def reversible_exchange(
    a, b, forward_rate, reverse_rate,
    dt=.1, steps=40
):

    a, b, kf, kr, dt = map(
        finite,
        [a, b, forward_rate, reverse_rate, dt]
    )

    if min(a, b, kf, kr) < 0 or dt <= 0:
        raise ValueError("Invalid exchange parameters")

    if not isinstance(steps, int) or not 1 <= steps <= 500:
        raise ValueError("Invalid step count")

    if kf + kr <= 0:
        raise ValueError("No active exchange")

    if dt * (kf + kr) > 1:
        raise ValueError("Time step too large")

    total = a + b

    timeline = []

    for i in range(steps + 1):

        forward = kf * a
        reverse = kr * b

        timeline.append({
            "time": i * dt,
            "a": a,
            "b": b,
            "forward_rate": forward,
            "reverse_rate": reverse
        })

        if i == steps:
            break

        change = (forward - reverse) * dt

        a -= change
        b += change

        if min(a, b) < -1e-9:
            raise ValueError("Negative quantity")

        if not math.isclose(
            a + b, total,
            rel_tol=1e-9, abs_tol=1e-9
        ):
            raise ValueError("Conservation violated")

    return {
        "mechanism": "reversible_exchange",
        "assumption": "Closed first-order A reversible B model",
        "equilibrium_a": total * kr / (kf + kr),
        "equilibrium_b": total * kf / (kf + kr),
        "timeline": timeline
    }


def rotating_field(
    amplitude=1, frequency=50,
    samples=24, reverse=False
):

    amplitude = finite(amplitude)
    frequency = finite(frequency)

    if amplitude <= 0 or frequency <= 0:
        raise ValueError("Invalid field parameters")

    if not isinstance(samples, int) or not 4 <= samples <= 360:
        raise ValueError("Invalid sample count")

    direction = -1 if reverse else 1
    timeline = []

    for i in range(samples + 1):

        t = i / (samples * frequency)
        theta = direction * 2 * math.pi * frequency * t

        currents = []
        x = 0.0
        y = 0.0

        for phase in range(3):

            phi = phase * 2 * math.pi / 3

            current = amplitude * math.cos(theta - phi)

            currents.append(current)

            x += current * math.cos(phi)
            y += current * math.sin(phi)

        timeline.append({
            "time": t,
            "phase_currents": currents,
            "field_x": x,
            "field_y": y,
            "magnitude": math.hypot(x, y),
            "angle_degrees": math.degrees(theta)
        })

    return {
        "mechanism": "rotating_field",
        "assumption": "Ideal balanced three-phase winding",
        "timeline": timeline
    }
