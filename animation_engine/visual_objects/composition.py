
import math

import numpy as np

from manim import (
    VGroup,
    Text,
    WHITE,
    DOWN,
    config,
)

from .registry import create_visual_object


def get_safe_area():

    frame_width = float(config.frame_width)
    frame_height = float(config.frame_height)

    return {
        "width": frame_width * 0.88,
        "height": frame_height * 0.60,
        "center": np.array([
            0.0,
            -frame_height * 0.02,
            0.0,
        ]),
    }


def fit_object(group, max_width, max_height):

    if max_width <= 0 or max_height <= 0:
        raise ValueError("Invalid layout dimensions.")

    if group.width > max_width:
        group.scale_to_fit_width(max_width)

    if group.height > max_height:
        group.scale_to_fit_height(max_height)

    return group


def create_label(name, max_width):

    label = Text(
        name,
        font_size=20,
        color=WHITE,
    )

    if label.width > max_width:
        label.scale_to_fit_width(max_width)

    return label


def prepare_objects(selection):

    selected = selection.get(
        "selected_objects", []
    )

    prepared = []

    seen = set()

    for item in selected:

        object_id = item["object_id"]

        if object_id in seen:
            raise ValueError(
                f"Duplicate object: {object_id}"
            )

        seen.add(object_id)

        result = create_visual_object(
            object_id
        )

        result["score"] = item.get(
            "score", 0
        )

        prepared.append(result)

    return prepared


def create_labelled_group(
    item,
    max_width,
    max_height,
):

    visual = item["group"]

    fit_object(
        visual,
        max_width,
        max_height * 0.78,
    )

    label = create_label(
        item["name"],
        max_width * 0.95,
    )

    label.next_to(
        visual,
        DOWN,
        buff=0.12,
    )

    group = VGroup(
        visual,
        label,
    )

    fit_object(
        group,
        max_width,
        max_height,
    )

    item["label"] = label
    item["labelled_group"] = group

    return group


def apply_grid_layout(objects, area):

    count = len(objects)

    columns = min(
        2,
        count,
    )

    rows = math.ceil(
        count / columns
    )

    cell_width = (
        area["width"] / columns
    )

    cell_height = (
        area["height"] / rows
    )

    for index, item in enumerate(objects):

        row = index // columns
        column = index % columns

        remaining = count - row * columns

        items_in_row = min(
            columns,
            remaining,
        )

        x = (
            column
            - (items_in_row - 1) / 2
        ) * cell_width

        y = (
            (rows - 1) / 2 - row
        ) * cell_height

        group = create_labelled_group(
            item,
            cell_width * 0.82,
            cell_height * 0.82,
        )

        group.move_to(
            area["center"]
            + np.array([x, y, 0])
        )


def apply_central_focus_layout(
    objects,
    area,
):

    main = objects[0]

    supporting = objects[1:]

    width = area["width"]
    height = area["height"]
    center = area["center"]

    if not supporting:

        group = create_labelled_group(
            main,
            width * 0.85,
            height * 0.85,
        )

        group.move_to(center)

        return

    main_group = create_labelled_group(
        main,
        width * 0.48,
        height * 0.48,
    )

    main_group.move_to(center)

    # Four non-overlapping supporting slots.
    slots = [
        (-0.30, 0.37),
        (0.30, 0.37),
        (-0.30, -0.37),
        (0.30, -0.37),
    ]

    for item, (x, y) in zip(
        supporting,
        slots,
    ):

        group = create_labelled_group(
            item,
            width * 0.34,
            height * 0.22,
        )

        group.move_to(
            center + np.array([
                width * x,
                height * y,
                0,
            ])
        )


def validate_composition(objects, area):

    errors = []

    center = area["center"]

    left = center[0] - area["width"] / 2
    right = center[0] + area["width"] / 2

    bottom = center[1] - area["height"] / 2
    top = center[1] + area["height"] / 2

    tolerance = 0.001

    for item in objects:

        group = item["labelled_group"]

        if (
            group.get_left()[0] < left - tolerance
            or group.get_right()[0] > right + tolerance
            or group.get_bottom()[1] < bottom - tolerance
            or group.get_top()[1] > top + tolerance
        ):

            errors.append(
                f"Object outside safe area: "
                f"{item['object_id']}"
            )

    for i in range(len(objects)):

        first = objects[i]["labelled_group"]

        for j in range(i + 1, len(objects)):

            second = objects[j]["labelled_group"]

            overlap_x = (
                min(
                    first.get_right()[0],
                    second.get_right()[0],
                )
                - max(
                    first.get_left()[0],
                    second.get_left()[0],
                )
            )

            overlap_y = (
                min(
                    first.get_top()[1],
                    second.get_top()[1],
                )
                - max(
                    first.get_bottom()[1],
                    second.get_bottom()[1],
                )
            )

            if (
                overlap_x > tolerance
                and overlap_y > tolerance
            ):

                errors.append(
                    "Object overlap: "
                    f"{objects[i]['object_id']} "
                    f"and {objects[j]['object_id']}"
                )

    return {
        "valid": not errors,
        "errors": errors,
    }


def compose_visual_objects(
    selection,
    layout="auto",
):

    supported_layouts = {
        "auto",
        "central_focus",
        "grid",
    }

    if layout not in supported_layouts:

        raise ValueError(
            f"Unsupported layout: {layout}"
        )

    objects = prepare_objects(selection)

    if not objects:

        return {
            "status": "no_visual_objects",
            "layout": None,
            "objects": [],
            "group": VGroup(),
            "object_count": 0,
            "additional_ai_calls": 0,
        }

    area = get_safe_area()

    if layout == "auto":

        if (
            len(objects) <= 5
            and objects[0]["parts"]
        ):

            layout = "central_focus"

        else:

            layout = "grid"

    if layout == "central_focus":

        if len(objects) > 5:

            layout = "grid"

        else:

            apply_central_focus_layout(
                objects,
                area,
            )

    if layout == "grid":

        apply_grid_layout(
            objects,
            area,
        )

    validation = validate_composition(
        objects,
        area,
    )

    if not validation["valid"]:

        # Fall back to the more regular layout.
        if layout != "grid":

            layout = "grid"

            apply_grid_layout(
                objects,
                area,
            )

            validation = validate_composition(
                objects,
                area,
            )

    if not validation["valid"]:

        raise ValueError(
            validation["errors"]
        )

    combined = VGroup(
        *[
            item["labelled_group"]
            for item in objects
        ]
    )

    positions = []

    for item in objects:

        position = item[
            "group"
        ].get_center()

        positions.append({
            "object_id": item["object_id"],
            "position": [
                round(float(value), 4)
                for value in position
            ],
        })

    return {
        "status": "composition_ready",
        "layout": layout,
        "objects": objects,
        "group": combined,
        "object_count": len(objects),
        "positions": positions,
        "validation": validation,
        "additional_ai_calls": 0,
    }
