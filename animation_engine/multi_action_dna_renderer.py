"""
Action-synchronized DNA replication renderer.

Reuses existing DNA visual objects, scientific rules
and the shared multi-movement rendering context.
"""

from manim import (
    VGroup,
    Text,
    FadeIn,
    FadeOut,
    Create,
    Transform,
    DOWN,
    LEFT,
    RIGHT,
    UP,
    config,
)

from animation_engine.visual_objects.registry import (
    create_visual_object,
)

from animation_engine.multi_action_render_context import (
    MultiActionRenderContext,
)

from stem_engine.scientific_rules import (
    simulate_dna_replication,
)

from stem_engine.scientific_action_registry import (
    get_scientific_actions,
)

from stem_engine.action_timeline import (
    validate_action_timeline,
)


DNA_ACTION_WEIGHTS = {
    "original_dna": [2, 3],
    "separation": [2, 3],
    "pairing": [2, 3, 2],
    "daughter_molecules": [3, 2],
}


def render_multi_action_dna(
    scene,
    timeline,
    sequence="ATCGAT",
):

    validate_action_timeline(timeline)

    expected_ids = [
        item["action_id"]
        for item in get_scientific_actions(
            "biology",
            "dna_replication",
        )
    ]

    actual_ids = [
        item["action_id"]
        for item in timeline["actions"]
    ]

    if expected_ids != actual_ids:
        raise ValueError(
            "DNA action sequence mismatch."
        )

    if abs(
        float(config.frame_rate)
        - timeline["fps"]
    ) > 0.001:
        raise ValueError(
            "DNA timeline FPS mismatch."
        )

    simulation = simulate_dna_replication(
        sequence
    )

    original, complement = simulation[
        "original_strands"
    ]

    daughters_data = simulation[
        "daughter_molecules"
    ]

    if len(daughters_data) != 2:
        raise ValueError(
            "Two daughter molecules required."
        )

    if daughters_data[0] != {
        "original_strand": original,
        "new_strand": complement,
    }:
        raise ValueError(
            "First daughter structure mismatch."
        )

    if daughters_data[1] != {
        "original_strand": complement,
        "new_strand": original,
    }:
        raise ValueError(
            "Second daughter structure mismatch."
        )

    if len(original) < 2:
        raise ValueError(
            "At least two base pairs required."
        )

    for action in timeline["actions"]:

        minimum = len(
            DNA_ACTION_WEIGHTS[
                action["action_id"]
            ]
        )

        if action["frame_count"] < minimum * 2:
            raise ValueError(
                "Insufficient DNA movement frames."
            )

    context = MultiActionRenderContext(
        scene,
        timeline,
    )

    visual_width = config.frame_width * 0.86
    visual_height = config.frame_height * 0.40

    original_color = "#60A5FA"
    new_color = "#22C55E"

    def fit_visual(group):

        if group.width > visual_width:
            group.scale_to_fit_width(
                visual_width
            )

        if group.height > visual_height:
            group.scale_to_fit_height(
                visual_height
            )

        return group

    def caption(message):

        label = Text(
            message,
            font_size=24,
            color="#FFFFFF",
        )

        if label.width > visual_width:
            label.scale_to_fit_width(
                visual_width
            )

        label.move_to(
            DOWN * config.frame_height * 0.36
        )

        return label

    title = Text(
        "DNA Replication",
        font_size=34,
        color="#FFFFFF",
    )

    if title.width > visual_width:
        title.scale_to_fit_width(
            visual_width
        )

    title.move_to(
        UP * config.frame_height * 0.40
    )

    # =====================================
    # ACTION 1: Original DNA
    # =====================================

    context.begin_action(
        "original_dna",
        DNA_ACTION_WEIGHTS["original_dna"],
    )

    helix_data = create_visual_object(
        "dna_helix",
        {"sequence": original},
    )

    helix = fit_visual(
        helix_data["group"]
    )

    label = caption(
        "Original DNA double helix"
    )

    context.execute_movement(
        FadeIn(title),
        FadeIn(helix),
        FadeIn(label),
    )

    ladder = create_visual_object(
        "dna_ladder",
        {"sequence": original},
    )

    fit_visual(ladder["group"])

    parts = ladder["parts"]

    left = parts["left_strand"]
    right = parts["right_strand"]
    bonds = parts["bonds"]

    left[0].set_color(original_color)
    right[0].set_color(original_color)

    context.execute_movement(
        FadeOut(helix),
        FadeIn(ladder["group"]),
        Transform(
            label,
            caption("Base pairs: A-T and C-G"),
        ),
    )

    context.finish_action()

    # =====================================
    # ACTION 2: Strand separation
    # =====================================

    context.begin_action(
        "separation",
        DNA_ACTION_WEIGHTS["separation"],
    )

    context.execute_movement(
        FadeOut(bonds),
        Transform(
            label,
            caption("Hydrogen bonds separate"),
        ),
    )

    scene.remove(ladder["group"])
    scene.add(left, right)

    distance = config.frame_width * 0.12

    context.execute_movement(
        left.animate.shift(LEFT * distance),
        right.animate.shift(RIGHT * distance),
        Transform(
            label,
            caption("Two original template strands"),
        ),
    )

    context.finish_action()

    # =====================================
    # ACTION 3: Complementary pairing
    # =====================================

    context.begin_action(
        "pairing",
        DNA_ACTION_WEIGHTS["pairing"],
    )

    daughter_one = create_visual_object(
        "dna_ladder",
        {"sequence": original},
    )

    daughter_two = create_visual_object(
        "dna_ladder",
        {"sequence": original},
    )

    first_parts = daughter_one["parts"]
    second_parts = daughter_two["parts"]

    old_left = first_parts["left_strand"]
    new_right = first_parts["right_strand"]

    new_left = second_parts["left_strand"]
    old_right = second_parts["right_strand"]

    old_left[0].set_color(original_color)
    old_right[0].set_color(original_color)

    new_left[0].set_color(new_color)
    new_right[0].set_color(new_color)

    daughters = VGroup(
        daughter_one["group"],
        daughter_two["group"],
    )

    daughters.arrange(
        RIGHT,
        buff=0.35,
    )

    fit_visual(daughters)

    context.execute_movement(
        Transform(left, old_left),
        Transform(right, old_right),
        Transform(
            label,
            caption("Original strands act as templates"),
        ),
    )

    context.execute_movement(
        FadeIn(
            new_right,
            shift=RIGHT * 0.15,
        ),
        FadeIn(
            new_left,
            shift=LEFT * 0.15,
        ),
        Transform(
            label,
            caption("New complementary strands"),
        ),
    )

    context.execute_movement(
        Create(first_parts["bonds"]),
        Create(second_parts["bonds"]),
        Transform(
            label,
            caption("Complementary bases pair"),
        ),
    )

    context.finish_action()

    # =====================================
    # ACTION 4: Daughter DNA molecules
    # =====================================

    context.begin_action(
        "daughter_molecules",
        DNA_ACTION_WEIGHTS["daughter_molecules"],
    )

    legend = VGroup(
        Text(
            "Blue: original backbone",
            font_size=20,
            color=original_color,
        ),
        Text(
            "Green: new backbone",
            font_size=20,
            color=new_color,
        ),
    )

    legend.arrange(
        DOWN,
        buff=0.12,
    )

    if legend.width > visual_width:
        legend.scale_to_fit_width(
            visual_width
        )

    legend.move_to(
        DOWN * config.frame_height * 0.26
    )

    context.execute_movement(
        FadeIn(legend),
        Transform(
            label,
            caption("Two daughter DNA molecules"),
        ),
    )

    context.execute_movement()

    context.finish_action()

    synchronization = (
        context.get_synchronization_report()
    )

    return {
        "status": "dna_replication_rendered",
        "model": "dna_replication",
        "original_sequence": original,
        "complementary_sequence": complement,
        "daughter_molecules": 2,
        "daughter_strands": daughters_data,
        "replication_type": "semi_conservative",
        "structure_validated": True,
        "action_synchronization_report":
            synchronization,
        "additional_ai_calls": 0,
    }
