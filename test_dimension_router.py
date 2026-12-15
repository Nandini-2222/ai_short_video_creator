
from animation_engine.dimension_router import (
    select_dimension_route,
    get_3d_capabilities,
)


# Format:
# topic, preference, expected dimension,
# expected route, expected model, fallback

TEST_CASES = [

    # Automatic 3D selection

    (
        "Water molecule", "auto",
        "3d", "specialized_3d",
        "water", False,
    ),

    (
        "Methane molecular structure", "auto",
        "3d", "specialized_3d",
        "methane", False,
    ),

    (
        "Gradient Descent", "auto",
        "3d", "specialized_3d",
        "gradient_descent", False,
    ),

    # Automatic 2D selection

    (
        "Projectile Motion", "auto",
        "2d", "specialized_2d",
        "projectile_motion", False,
    ),

    (
        "K-Means Clustering", "auto",
        "2d", "specialized_2d",
        "kmeans", False,
    ),

    (
        "Ohm's Law", "auto",
        "2d", "specialized_2d",
        "electrical_circuit", False,
    ),

    # Explicit 3D selection

    (
        "Projectile Motion", "3d",
        "3d", "specialized_3d",
        "projectile", False,
    ),

    (
        "3D Projectile Motion", "auto",
        "3d", "specialized_3d",
        "projectile", False,
    ),

    (
        "CH4 structure", "3d",
        "3d", "specialized_3d",
        "methane", False,
    ),

    # Explicit 2D selection

    (
        "Water molecule", "2d",
        "2d", "specialized_2d",
        "water", False,
    ),

    (
        "Gradient Descent", "2d",
        "2d", "generalized_2d",
        None, False,
    ),

    # Unsupported 3D fallback

    (
        "Ohm's Law", "3d",
        "2d", "specialized_2d",
        "electrical_circuit", True,
    ),

    (
        "DNA Replication", "3d",
        "2d", "generalized_2d",
        None, True,
    ),

    (
        "3D Photosynthesis", "auto",
        "2d", "generalized_2d",
        None, True,
    ),

    # Generalized educational topics

    (
        "Photosynthesis", "auto",
        "2d", "generalized_2d",
        None, False,
    ),

    (
        "DNA Replication", "auto",
        "2d", "generalized_2d",
        None, False,
    ),

    (
        "Compare Free Fall and Projectile Motion",
        "auto",
        "2d", "generalized_2d",
        None, False,
    ),

    (
        "Advanced Gradient Descent", "3d",
        "2d", "generalized_2d",
        None, True,
    ),

    (
        "Water molecule", "automatic",
        "3d", "specialized_3d",
        "water", False,
    ),

]


print("=" * 60)
print("AUTOMATIC DIMENSION ROUTING TESTS")
print("=" * 60)


for (
    topic,
    preference,
    expected_dimension,
    expected_route,
    expected_model,
    expected_fallback,
) in TEST_CASES:

    result = select_dimension_route(
        topic,
        preference,
    )

    assert result["status"] == (
        "dimension_route_ready"
    ), result

    assert result["selected_dimension"] == (
        expected_dimension
    ), result

    assert result["route_type"] == (
        expected_route
    ), result

    assert result["model"] == (
        expected_model
    ), result

    assert result["fallback_used"] == (
        expected_fallback
    ), result

    assert result["additional_ai_calls"] == 0

    print(

        f"PASS: {topic} [{preference}]"

        f" -> {expected_route}"

        f" / {expected_model}"

        f" / fallback={expected_fallback}"

    )


print("\n" + "=" * 60)
print("INVALID INPUT TESTS")
print("=" * 60)


INVALID_CASES = [

    ("", "auto"),

    (None, "auto"),

    ("Water molecule", "4d"),

    ("Water molecule", None),

    ("3D", "auto"),

]


for topic, dimension in INVALID_CASES:

    try:

        select_dimension_route(
            topic,
            dimension,
        )

    except ValueError:

        print(
            f"PASS: Rejected {topic!r}, "
            f"{dimension!r}"
        )

    else:

        raise AssertionError(
            "Invalid input was accepted."
        )


print("\n" + "=" * 60)

print(
    "Supported 3D models:",
    len(get_3d_capabilities()),
)

print(
    "Dimension routing tests:",
    len(TEST_CASES),
)

print(
    "Invalid input tests:",
    len(INVALID_CASES),
)

print("Additional AI calls: 0")

print(
    "\nALL DIMENSION ROUTING TESTS PASSED"
)
