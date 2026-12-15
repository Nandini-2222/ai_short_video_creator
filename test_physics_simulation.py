
import math

from animation_engine.visual_objects.physics_simulation import (
    prepare_physics_simulation,
    get_simulation_state,
)


print("=" * 60)
print("PHYSICS SIMULATION ADAPTER TEST")
print("=" * 60)


# TEST 1: Free fall

simulation = prepare_physics_simulation(
    "free_fall",
    {
        "initial_height": 10,
        "initial_velocity": 0,
        "gravity": 9.81,
        "fps": 30,
    },
)

duration = simulation[
    "physical_duration_seconds"
]

initial = get_simulation_state(
    simulation, 0
)

final = get_simulation_state(
    simulation, duration
)

assert abs(
    duration - math.sqrt(20 / 9.81)
) < 0.001

assert abs(
    initial["position"][1] - 10
) < 0.001

assert abs(
    final["position"][1]
) < 0.001

assert abs(
    final["speed"] - math.sqrt(2 * 9.81 * 10)
) < 0.001

print(
    "PASS: Free Fall",
    "| Time:", round(duration, 4),
    "| Impact speed:", round(final["speed"], 4),
)


# TEST 2: Projectile motion

simulation = prepare_physics_simulation(
    "projectile",
    {
        "speed": 10,
        "angle_degrees": 45,
        "gravity": 9.81,
    },
)

final = get_simulation_state(
    simulation,
    simulation["physical_duration_seconds"],
)

expected_range = 100 / 9.81

assert abs(
    final["position"][0] - expected_range
) < 0.001

assert abs(
    final["position"][1]
) < 0.001

assert abs(
    final["speed"] - 10
) < 0.001

print(
    "PASS: Projectile Motion",
    "| Range:", round(final["position"][0], 4),
)


# TEST 3: Circular motion

simulation = prepare_physics_simulation(
    "circular",
    {
        "radius": 2,
        "angular_speed": 1,
        "duration": 6,
    },
)

for point in simulation["points"]:

    assert abs(
        math.hypot(*point) - 2
    ) < 0.001

for speed in simulation["speeds"]:

    assert abs(speed - 2) < 0.001

print(
    "PASS: Circular Motion",
    "| Radius: 2",
    "| Constant speed: 2",
)


# TEST 4: Pendulum

simulation = prepare_physics_simulation(
    "pendulum",
    {
        "length": 2,
        "angle_degrees": 10,
        "gravity": 9.81,
        "duration": 6,
    },
)

for point in simulation["points"]:

    assert abs(
        math.hypot(*point) - 2
    ) < 0.001

initial = get_simulation_state(
    simulation, 0
)

assert abs(initial["speed"]) < 0.001

print(
    "PASS: Simple Pendulum",
    "| String length remains constant",
)


# TEST 5: Unsupported model

try:

    prepare_physics_simulation(
        "unknown_model"
    )

except ValueError:

    print(
        "PASS: Unsupported model rejected"
    )

else:

    raise AssertionError(
        "Unsupported model was accepted."
    )


print("\nALL PHYSICS SIMULATION TESTS PASSED")
