
from animation_engine.animation_router import (
    select_animation_route,
    load_specialized_renderer,
    get_animation_capabilities,
)


TEST_CASES = [

    # Physics

    ("Free Fall", "physics", "free_fall"),

    (
        "Explain projectile motion",
        "physics",
        "projectile_motion",
    ),

    (
        "Uniform circular motion",
        "physics",
        "circular_motion",
    ),

    (
        "Simple pendulum",
        "physics",
        "pendulum",
    ),

    # Molecular structures

    (
        "Water molecule",
        "molecular_structure",
        "water",
    ),

    (
        "CO₂ structure",
        "molecular_structure",
        "carbon_dioxide",
    ),

    (
        "Hydrogen molecule",
        "molecular_structure",
        "hydrogen",
    ),

    # Chemical interactions

    (
        "Ionic bonding",
        "chemical_interaction",
        "sodium_chloride",
    ),

    (
        "Magnesium oxide formation",
        "chemical_interaction",
        "magnesium_oxide",
    ),

    (
        "O₂ bonding",
        "chemical_interaction",
        "oxygen",
    ),

    (
        "Triple covalent bond",
        "chemical_interaction",
        "nitrogen",
    ),

    # Machine Learning

    (
        "Artificial Neural Network",
        "machine_learning",
        "neural_network",
    ),

    (
        "How does K-Means clustering work?",
        "machine_learning",
        "kmeans",
    ),

    (
        "Linear Regression Training",
        "machine_learning",
        "linear_regression",
    ),

    # Engineering

    (
        "Client-server communication",
        "engineering",
        "client_server",
    ),

    (
        "Ohm's Law",
        "engineering",
        "electrical_circuit",
    ),

    (
        "Gear transmission",
        "engineering",
        "gear_transmission",
    ),

]


print("=" * 60)
print("SPECIALIZED ANIMATION ROUTING")
print("=" * 60)


for topic, engine, model in TEST_CASES:

    result = select_animation_route(
        topic
    )

    assert result["route_type"] == (
        "specialized"
    ), result

    assert result["engine"] == engine, result

    assert result["model"] == model, result

    assert result["additional_ai_calls"] == 0

    renderer = load_specialized_renderer(
        result
    )

    assert callable(renderer)

    print(
        f"PASS: {topic}"
        f" -> {engine}/{model}"
    )


print("\n" + "=" * 60)
print("GENERALIZED ROUTING")
print("=" * 60)


GENERALIZED_TOPICS = [

    "Photosynthesis",

    "DNA Replication",

    "Water Cycle",

    "Compiler Working",

    "Gradient Descent",

    "Decision Tree",

    "Quadratic Equation",

    "Formation of Mountains",

    "Compare Free Fall and Projectile Motion",

    "Neural Network Backpropagation",

]


for topic in GENERALIZED_TOPICS:

    result = select_animation_route(
        topic
    )

    assert result["route_type"] == (
        "generalized"
    ), result

    assert result["additional_ai_calls"] == 0

    print(
        f"PASS: {topic}"
        " -> generalized pipeline"
    )


print("\n" + "=" * 60)
print("INVALID INPUT VALIDATION")
print("=" * 60)


for topic in [
    "",
    "   ",
    None,
    123,
]:

    try:

        select_animation_route(topic)

    except ValueError:

        print(
            f"PASS: Rejected {topic!r}"
        )

    else:

        raise AssertionError(
            f"Accepted invalid topic: {topic!r}"
        )


capabilities = get_animation_capabilities()

model_count = sum(

    len(item["models"])

    for item in capabilities.values()

)


print("\n" + "=" * 60)

print(
    "Specialized engines:",
    len(capabilities),
)

print(
    "Specialized animation models:",
    model_count,
)

print(
    "Specialized routing tests:",
    len(TEST_CASES),
)

print(
    "Generalized routing tests:",
    len(GENERALIZED_TOPICS),
)

print("Invalid input tests: 4")

print("Additional AI calls: 0")

print(
    "\nALL ANIMATION ROUTING TESTS PASSED"
)
