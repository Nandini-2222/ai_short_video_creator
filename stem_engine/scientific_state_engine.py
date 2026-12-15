
"""Reusable deterministic scientific state-transition engine."""

import math
from copy import deepcopy


def number(value):

    if isinstance(value, bool):
        raise ValueError("Boolean is not a scientific value")

    if not isinstance(value, (int, float)):
        raise ValueError("Numeric value required")

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    return float(value)


def execute_state_model(model):

    state = deepcopy(model["initial_state"])
    transitions = model["transitions"]
    constraints = model.get("constraints", [])

    if not isinstance(state, dict) or not state:
        raise ValueError("Missing initial state")

    if not 1 <= len(transitions) <= 100:
        raise ValueError("Invalid transition count")

    for key, value in state.items():
        state[key] = number(value)

    initial = deepcopy(state)

    def check_constraints(candidate):

        for constraint in constraints:

            kind = constraint["type"]
            keys = constraint["variables"]

            if not keys or len(set(keys)) != len(keys):
                raise ValueError("Invalid constraint variables")

            values = [candidate[k] for k in keys]

            if kind == "nonnegative":

                if any(v < -1e-9 for v in values):
                    raise ValueError("Negative state rejected")

            elif kind == "conservation":

                expected = sum(initial[k] for k in keys)

                if not math.isclose(
                    sum(values), expected,
                    rel_tol=1e-9, abs_tol=1e-9
                ):
                    raise ValueError("Conservation violated")

            elif kind == "bounds":

                lower = number(constraint["minimum"])
                upper = number(constraint["maximum"])

                if lower > upper:
                    raise ValueError("Invalid bounds")

                if any(
                    not lower <= v <= upper
                    for v in values
                ):
                    raise ValueError("State outside bounds")

            else:
                raise ValueError("Unknown constraint")

    check_constraints(state)

    timeline = [{
        "step": 0,
        "state": deepcopy(state)
    }]

    for index, transition in enumerate(transitions, 1):

        candidate = deepcopy(state)
        op = transition["op"]

        if op == "transfer":

            source = transition["source"]
            target = transition["target"]
            amount = number(transition["amount"])

            if source == target or amount < 0:
                raise ValueError("Invalid transfer")

            candidate[source] -= amount
            candidate[target] += amount

        elif op in {
            "set", "add", "multiply",
            "minimum", "maximum"
        }:

            key = transition["variable"]
            value = number(transition["value"])

            if key not in candidate:
                raise ValueError("Unknown state variable")

            if op == "set":
                candidate[key] = value

            elif op == "add":
                candidate[key] += value

            elif op == "multiply":
                candidate[key] *= value

            elif op == "minimum":
                candidate[key] = min(
                    candidate[key], value
                )

            elif op == "maximum":
                candidate[key] = max(
                    candidate[key], value
                )

        else:
            raise ValueError("Unsupported operation")

        for value in candidate.values():
            number(value)

        check_constraints(candidate)

        state = candidate

        timeline.append({
            "step": index,
            "operation": deepcopy(transition),
            "state": deepcopy(state)
        })

    return {
        "status": "executed",
        "initial_state": initial,
        "final_state": state,
        "timeline": timeline,
        "constraint_checks_passed": True,
        "factual_accuracy_verified": False
    }


def compile_motion_actions(
    execution, bindings, duration=12
):

    duration = number(duration)

    if not 3 <= duration <= 60:
        raise ValueError("Invalid duration")

    timeline = execution["timeline"]

    actions = []

    for before, after in zip(
        timeline, timeline[1:]
    ):

        previous = before["state"]
        current = after["state"]

        for binding in bindings:

            variable = binding["variable"]
            old = previous[variable]
            new = current[variable]

            if math.isclose(old, new):
                continue

            kind = binding["type"]
            ident = binding["object_id"]

            if kind == "rotation":

                scale = number(
                    binding.get("scale", 1)
                )

                actions.append({
                    "op": "rotate",
                    "id": ident,
                    "degrees": (new-old)*scale
                })

            elif kind == "position":

                scale = number(
                    binding.get("scale", 1)
                )

                axis = binding["axis"]
                fixed = number(
                    binding.get("fixed", 0)
                )

                coordinate = new*scale

                if axis == "x":
                    point = [coordinate, fixed]

                elif axis == "y":
                    point = [fixed, coordinate]

                else:
                    raise ValueError("Invalid axis")

                if any(
                    not -1 <= v <= 1 for v in point
                ):
                    raise ValueError("Position outside frame")

                actions.append({
                    "op": "move",
                    "id": ident,
                    "to": point
                })

            elif kind == "value":

                prefix = binding.get("prefix", "")

                label = f"{prefix}{new:.3g}"

                if len(label) > 40:
                    raise ValueError("Label too long")

                actions.append({
                    "op": "state",
                    "id": ident,
                    "label": label
                })

            else:
                raise ValueError("Unknown visual binding")

    if not 1 <= len(actions) <= 24:
        raise ValueError("Invalid action count")

    seconds = duration/len(actions)

    if seconds < .2:
        raise ValueError("Insufficient action duration")

    for i, action in enumerate(actions):

        action["start"] = i*seconds
        action["seconds"] = seconds

    return actions
