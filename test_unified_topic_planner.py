
from stem_engine.unified_topic_planner import (
    create_unified_topic_plan,
)


test_cases = [

    (
        "Free Fall",
        "beginner",
        "auto",
        "specialized_2d",
        "existing_deterministic",
        False,
    ),

    (
        "Projectile Motion",
        "beginner",
        "auto",
        "specialized_2d",
        "existing_deterministic",
        False,
    ),

    (
        "Projectile Motion",
        "beginner",
        "3d",
        "specialized_3d",
        "existing_deterministic",
        False,
    ),

    (
        "Water Molecule",
        "beginner",
        "auto",
        "specialized_3d",
        "specialized_structured",
        False,
    ),

    (
        "Water Molecule",
        "beginner",
        "2d",
        "specialized_2d",
        "specialized_structured",
        False,
    ),

    (
        "Methane",
        "beginner",
        "auto",
        "specialized_3d",
        "specialized_structured",
        False,
    ),

    (
        "Gradient Descent",
        "beginner",
        "auto",
        "specialized_3d",
        "specialized_structured",
        False,
    ),

    (
        "K-Means Clustering",
        "beginner",
        "auto",
        "specialized_2d",
        "specialized_structured",
        False,
    ),

    (
        "Artificial Neural Network",
        "beginner",
        "auto",
        "specialized_2d",
        "existing_deterministic",
        False,
    ),

    (
        "Ohm's Law",
        "beginner",
        "auto",
        "specialized_2d",
        "specialized_structured",
        False,
    ),

    (
        "Ohm's Law",
        "beginner",
        "3d",
        "specialized_2d",
        "specialized_structured",
        True,
    ),

    (
        "Photosynthesis",
        "beginner",
        "auto",
        "generalized_2d",
        "existing_hybrid",
        False,
    ),

    (
        "DNA Replication",
        "beginner",
        "3d",
        "generalized_2d",
        "existing_hybrid",
        True,
    ),

    (
        "Compare Free Fall and Projectile Motion",
        "beginner",
        "auto",
        "generalized_2d",
        "existing_hybrid",
        False,
    ),

    (
        "Gradient Descent",
        "advanced",
        "auto",
        "generalized_2d",
        "existing_hybrid",
        True,
    ),

    (
        "Free Fall",
        "intermediate",
        "auto",
        "generalized_2d",
        "existing_hybrid",
        False,
    ),

]


print("=" * 60)
print("UNIFIED TOPIC PLANNER TESTS")
print("=" * 60)


for (
    topic,
    level,
    dimension,
    expected_route,
    expected_content,
    expected_fallback,
) in test_cases:

    print("\n" + "-" * 60)

    plan = create_unified_topic_plan(
        topic=topic,
        level=level,
        dimension=dimension,
    )

    assert plan["status"] == (
        "unified_topic_plan_ready"
    )

    assert plan["route_type"] == expected_route

    assert plan["content_strategy"] == (
        expected_content
    )

    assert plan["fallback_used"] == (
        expected_fallback
    )

    assert plan["scene_count"] == 6

    assert plan["mechanism_scene_number"] == 3

    assert plan["additional_ai_calls"] == 0

    assert plan["instruction_dimension"] == "2d"

    assert plan["content_generated"] is False

    assert plan["rendering_completed"] is False

    if plan["specialized"]:

        assert plan["subject"]

        assert plan["model"]

    if expected_content == "existing_deterministic":

        assert plan["deterministic_generator_id"]

    print(
        "PASS:",
        topic,
        f"[{level}, {dimension}]",
        "->",
        expected_route,
        "/",
        expected_content,
    )


invalid_cases = [

    ("", "beginner", "auto"),

    (None, "beginner", "auto"),

    ("Free Fall", "expert", "auto"),

    ("Free Fall", "beginner", "4d"),

    ("Free Fall", "beginner", None),

]


print("\n" + "=" * 60)
print("INVALID INPUT TESTS")
print("=" * 60)


for topic, level, dimension in invalid_cases:

    try:

        create_unified_topic_plan(
            topic=topic,
            level=level,
            dimension=dimension,
        )

    except ValueError:

        print(
            "PASS: Rejected",
            repr(topic),
            repr(level),
            repr(dimension),
        )

    else:

        raise AssertionError(
            "Invalid input was accepted."
        )


print("\n" + "=" * 60)

print(
    "Topic planning tests:",
    len(test_cases),
)

print(
    "Invalid input tests:",
    len(invalid_cases),
)

print("Additional AI calls: 0")

print("Videos rendered: 0")

print("\nALL UNIFIED TOPIC PLANNER TESTS PASSED")

print("=" * 60)
