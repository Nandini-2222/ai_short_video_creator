from manim import (
    VGroup,
    Text,
    FadeIn,
    FadeOut,
    Create,
    Transform,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    config,
)

from animation_engine.visual_objects.registry import (
    create_visual_object,
)

from animation_engine.visual_objects.scientific_movements import (
    separate_objects,
)

from stem_engine.scientific_rules import (
    simulate_dna_replication,
)


def render_dna_replication(
    scene,
    sequence="ATCGAT",
    playback_duration=15.0,
):

    if playback_duration < 6:
        raise ValueError(
            "DNA replication requires at least 6 seconds."
        )

    start_time = scene.renderer.time

    simulation = simulate_dna_replication(sequence)

    original = simulation["original_strands"][0]
    complement = simulation["original_strands"][1]

    visual_width = config.frame_width * 0.88

    visual_height = config.frame_height * 0.48

    def fit_visual(group):

        if group.width > visual_width:
            group.scale_to_fit_width(visual_width)

        if group.height > visual_height:
            group.scale_to_fit_height(visual_height)

        return group

    def caption(message):

        label = Text(
            message,
            font_size=25,
            color="#FFFFFF",
        )

        if label.width > visual_width:
            label.scale_to_fit_width(visual_width)

        label.move_to(
            DOWN * config.frame_height * 0.33
        )

        return label

    # =====================================
    # Stage 1: Original DNA double helix
    # =====================================

    helix = create_visual_object(
        "dna_helix",
        {
            "sequence": original,
        },
    )["group"]

    fit_visual(helix)

    label = caption("Original DNA molecule")

    scene.play(
        FadeIn(helix),
        FadeIn(label),
        run_time=playback_duration * 0.10,
    )

    # =====================================
    # Stage 2: Show complementary base pairs
    # =====================================

    ladder = create_visual_object(
        "dna_ladder",
        {
            "sequence": original,
        },
    )

    fit_visual(ladder["group"])

    scene.play(
        FadeOut(helix),
        FadeIn(ladder["group"]),
        Transform(
            label,
            caption("Complementary base pairs"),
        ),
        run_time=playback_duration * 0.15,
    )

    parts = ladder["parts"]

    left = parts["left_strand"]
    right = parts["right_strand"]
    bonds = parts["bonds"]

    # =====================================
    # Stage 3: Separate template strands
    # =====================================

    scene.play(
        FadeOut(bonds),
        Transform(
            label,
            caption("DNA strands separate"),
        ),
        run_time=playback_duration * 0.10,
    )

    scene.remove(ladder["group"])
    scene.add(left, right)

    separate_objects(
        scene,
        left,
        right,
        distance=config.frame_width * 0.12,
        duration=playback_duration * 0.15,
    )

    # =====================================
    # Stage 4: New complementary strands
    # =====================================

    daughter_one = create_visual_object(
        "dna_ladder",
        {
            "sequence": original,
        },
    )

    daughter_two = create_visual_object(
        "dna_ladder",
        {
            "sequence": original,
        },
    )

    first = daughter_one["group"]
    second = daughter_two["group"]

    # Preserve old and new strand identities
    # using different backbone colors.

    daughter_one["parts"]["left_strand"][0].set_color(
        "#60A5FA"
    )

    daughter_one["parts"]["right_strand"][0].set_color(
        "#22C55E"
    )

    daughter_two["parts"]["left_strand"][0].set_color(
        "#22C55E"
    )

    daughter_two["parts"]["right_strand"][0].set_color(
        "#60A5FA"
    )

    daughters = VGroup(first, second)

    daughters.arrange(RIGHT, buff=0.35)

    fit_visual(daughters)

    old_left = daughter_one["parts"]["left_strand"]
    old_right = daughter_two["parts"]["right_strand"]

    new_right = daughter_one["parts"]["right_strand"]
    new_left = daughter_two["parts"]["left_strand"]

    first_bonds = daughter_one["parts"]["bonds"]
    second_bonds = daughter_two["parts"]["bonds"]

    scene.play(
        Transform(left, old_left),
        Transform(right, old_right),
        Transform(
            label,
            caption("New complementary strands form"),
        ),
        run_time=playback_duration * 0.15,
    )

    scene.play(
        FadeIn(new_right, shift=RIGHT * 0.2),
        FadeIn(new_left, shift=LEFT * 0.2),
        Create(first_bonds),
        Create(second_bonds),
        run_time=playback_duration * 0.15,
    )

    # =====================================
    # Stage 5: Two daughter DNA molecules
    # =====================================

    legend = VGroup(
        Text(
            "Blue: original backbone",
            font_size=18,
            color="#60A5FA",
        ),
        Text(
            "Green: new backbone",
            font_size=18,
            color="#22C55E",
        ),
    )

    legend.arrange(DOWN, buff=0.12)

    if legend.width > visual_width:
        legend.scale_to_fit_width(visual_width)

    legend.next_to(daughters, DOWN, buff=0.25)

    scene.play(
        Transform(
            label,
            caption("Two DNA molecules"),
        ),
        FadeIn(legend),
        run_time=playback_duration * 0.10,
    )

    remaining = playback_duration - (
        scene.renderer.time - start_time
    )

    if remaining >= 1 / config.frame_rate:
        scene.wait(remaining)

    return {
        "status": "dna_replication_rendered",
        "original_sequence": original,
        "complementary_sequence": complement,
        "daughter_molecules": 2,
        "replication_type": "semi_conservative",
        "additional_ai_calls": 0,
    }