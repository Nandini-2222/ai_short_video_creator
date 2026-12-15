
def sorting_trace(values, algorithm):

    a = list(values)
    steps = []

    def record(label, active=()):

        steps.append({
            "values": a.copy(),
            "active": list(active),
            "label": label
        })

    record("Initial array")

    if algorithm == "insertion_sort":

        for i in range(1, len(a)):

            j = i

            while j > 0 and a[j-1] > a[j]:

                a[j-1], a[j] = a[j], a[j-1]

                record(
                    "Move smaller value left",
                    (j-1, j)
                )

                j -= 1

            record("Sorted prefix", range(i+1))

    elif algorithm == "merge_sort":

        def merge(lo, hi):

            if hi-lo <= 1:
                return

            mid = (lo+hi)//2

            record("Divide array", range(lo, hi))

            merge(lo, mid)
            merge(mid, hi)

            left = a[lo:mid]
            right = a[mid:hi]

            merged = []

            while left and right:

                if left[0] <= right[0]:
                    merged.append(left.pop(0))
                else:
                    merged.append(right.pop(0))

            merged.extend(left)
            merged.extend(right)

            a[lo:hi] = merged

            record("Merge sorted halves", range(lo, hi))

        merge(0, len(a))

    elif algorithm == "bubble_sort":

        for end in range(len(a)-1, 0, -1):

            for j in range(end):

                if a[j] > a[j+1]:

                    a[j], a[j+1] = a[j+1], a[j]

                    record("Swap adjacent values", (j,j+1))

    else:
        raise ValueError(algorithm)

    record("Sorted array", range(len(a)))

    return steps


def shortest_path_trace():

    graph = {
        "A": {"B": 2, "C": 5},
        "B": {"A": 2, "C": 1, "D": 4},
        "C": {"A": 5, "B": 1, "D": 2},
        "D": {"B": 4, "C": 2}
    }

    distances = {
        node: float("inf")
        for node in graph
    }

    distances["A"] = 0

    visited = set()
    steps = []

    while len(visited) < len(graph):

        node = min(
            (n for n in graph if n not in visited),
            key=lambda n: distances[n]
        )

        visited.add(node)

        for neighbor, weight in graph[node].items():

            if neighbor not in visited:

                distances[neighbor] = min(
                    distances[neighbor],
                    distances[node] + weight
                )

        steps.append({
            "active": node,
            "visited": sorted(visited),
            "distances": distances.copy()
        })

    return graph, steps


def select_algorithm(package, scene):

    import re

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    if scene.get("role") in (
        "introduction", "intro", "summary", "recap"
    ):
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    topic = str(package.get("topic", "")).lower()
    narration = str(scene.get("narration", "")).lower()

    if re.search(
        r"compare|comparison|versus|\bvs\b",
        topic
    ):
        return None

    if re.search(r"\d", narration):
        return None

    if any(term in narration for term in (
        "time complexity", "space complexity",
        "worst-case", "worst case", "overhead"
    )):
        return None

    models = {
        "insertion sort": "insertion_sort",
        "merge sort": "merge_sort",
        "bubble sort": "bubble_sort",
        "dijkstra": "dijkstra"
    }

    matches = [
        model for phrase, model in models.items()
        if phrase in topic
    ]

    if len(matches) != 1:
        return None

    terms = (
        "array", "element", "sort", "merge",
        "vertex", "vertices", "distance",
        "node", "edge", "shortest path"
    )

    if not any(term in narration for term in terms):
        return None

    return matches[0]
