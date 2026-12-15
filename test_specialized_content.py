
import json
from pathlib import Path

from stem_engine.specialized_knowledge import (
    get_specialized_profile,
)

from stem_engine.unified_topic_planner import (
    create_unified_topic_plan,
)

from stem_engine.specialized_content_generator import (
    generate_specialized_content,
    validate_specialized_content,
)


models = {

    "physics": [
        "free_fall",
        "projectile_motion",
        "circular_motion",
        "pendulum",
    ],

    "molecular_structure": [
        "water",
        "hydrogen",
        "oxygen",
        "nitrogen",
        "carbon_dioxide",
        "hydrogen_chloride",
    ],

    "chemical_interaction": [
        "sodium_chloride",
        "magnesium_oxide",
        "hydrogen",
        "oxygen",
        "nitrogen",
    ],

    "machine_learning": [
        "neural_network",
        "kmeans",
        "linear_regression",
    ],

    "engineering": [
        "client_server",
        "electrical_circuit",
        "gear_transmission",
    ],

    "stem_3d": [
        "water",
        "methane",
        "gradient_descent",
        "projectile",
    ],

}


profile_count = 0
scene_count = 0

print("=" * 60)
print("SPECIALIZED CONTENT TESTS")
print("=" * 60)


for engine, engine_models in models.items():

    for model in engine_models:

        profile = get_specialized_profile(
            engine,
            model,
        )

        assert profile["title"]

        dimension = (
            "3d" if engine == "stem_3d" else "2d"
        )

        plan = {

            "status": "unified_topic_plan_ready",

            "topic": profile["title"],

            "subject": "STEM",

            "level": "beginner",

            "specialized": True,

            "engine": engine,

            "model": model,

            "requested_dimension": dimension,

            "selected_dimension": dimension,

        }

        package = generate_specialized_content(
            plan
        )

        assert validate_specialized_content(
            package
        )

        assert len(package["scenes"]) == 6

        assert package["additional_ai_calls"] == 0

        json.dumps(
            package,
            allow_nan=False,
        )

        profile_count += 1

        scene_count += len(package["scenes"])

        print(
            "PASS:",
            engine,
            "/",
            model,
        )


print("\n" + "=" * 60)
print("REAL TOPIC ROUTING TESTS")
print("=" * 60)


topics = [

    ("Free Fall", "auto"),

    ("Projectile Motion", "3d"),

    ("Water Molecule", "auto"),

    ("Water Molecule", "2d"),

    ("Methane", "auto"),

    ("Gradient Descent", "auto"),

    ("K-Means Clustering", "auto"),

    ("Artificial Neural Network", "auto"),

    ("Ohm's Law", "auto"),

]


output_dir = Path(
    "outputs/specialized_content_tests"
)

output_dir.mkdir(
    parents=True,
    exist_ok=True,
)


for index, (topic, dimension) in enumerate(
    topics,
    start=1,
):

    plan = create_unified_topic_plan(
        topic=topic,
        level="beginner",
        dimension=dimension,
    )

    package = generate_specialized_content(
        plan
    )

    assert validate_specialized_content(
        package
    )

    output_path = (
        output_dir / f"topic_{index:02d}.json"
    )

    output_path.write_text(
        json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("PASS: Real topic:", topic)


print("\n" + "=" * 60)

print("Specialized profiles tested:", profile_count)

print("Educational scenes generated:", scene_count)

print("Real topic routing tests:", len(topics))

print("Additional AI calls: 0")

print("Videos rendered: 0")

print("ALL SPECIALIZED CONTENT TESTS PASSED")

print("=" * 60)
