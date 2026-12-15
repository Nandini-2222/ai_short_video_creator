
import numpy as np

from stem_engine.simulation_engine.machine_learning import (
    sigmoid,
    relu,
    simulate_neural_network,
    simulate_kmeans,
    simulate_linear_regression,
)


print("=" * 60)
print("ACTIVATION FUNCTION TESTS")
print("=" * 60)


assert np.isclose(
    sigmoid([0])[0],
    0.5,
)

print("PASS: Sigmoid")


assert np.allclose(
    relu([-2, 0, 3]),
    [0, 0, 3],
)

print("PASS: ReLU")


print("\n" + "=" * 60)
print("NEURAL NETWORK TESTS")
print("=" * 60)


network = simulate_neural_network(

    inputs=[0.8, 0.4],

    weights=[

        [
            [0.5, -0.2, 0.3],
            [0.4, 0.8, -0.1],
        ],

        [
            [0.7],
            [-0.4],
            [0.6],
        ],

    ],

    biases=[

        [0.1, 0.05, 0.0],

        [0.1],

    ],

    activations=[
        "sigmoid",
        "sigmoid",
    ],

)


assert network["layer_sizes"] == [
    2, 3, 1
]

print("PASS: Network architecture")


assert np.allclose(

    network["layers"][0]["weighted_sums"],

    [0.66, 0.21, 0.20],

)

print("PASS: Weighted sum calculation")


expected_hidden = sigmoid(
    [0.66, 0.21, 0.20]
)

assert np.allclose(

    network["layers"][0]["outputs"],

    expected_hidden,

)

print("PASS: Hidden layer activation")


expected_output = sigmoid(

    expected_hidden @ np.array(
        [0.7, -0.4, 0.6]
    ) + 0.1

)

assert np.isclose(

    network["prediction"][0],

    expected_output,

)

print("PASS: Output prediction")

print(
    "Prediction:",
    round(network["prediction"][0], 6),
)


print("\n" + "=" * 60)
print("K-MEANS CLUSTERING TESTS")
print("=" * 60)


clustering = simulate_kmeans(

    points=[

        [0, 0],
        [0, 1],
        [1, 0],
        [1, 1],

        [8, 8],
        [8, 9],
        [9, 8],
        [9, 9],

    ],

    initial_centroids=[

        [0, 0],
        [8, 8],

    ],

)


assert clustering["cluster_count"] == 2

print("PASS: Cluster count")


assert clustering["final_assignments"] == [

    0, 0, 0, 0,

    1, 1, 1, 1,

]

print("PASS: Cluster assignments")


assert np.allclose(

    clustering["final_centroids"],

    [
        [0.5, 0.5],
        [8.5, 8.5],
    ],

)

print("PASS: Calculated centroids")


assert clustering["converged"]

print("PASS: Clustering convergence")

print(
    "Iterations:",
    clustering["iteration_count"],
)

print(
    "Final centroids:",
    clustering["final_centroids"],
)


print("\n" + "=" * 60)
print("LINEAR REGRESSION TRAINING TESTS")
print("=" * 60)


training = simulate_linear_regression(

    x=[0, 1, 2, 3, 4],

    y=[1, 3, 5, 7, 9],

    learning_rate=0.05,

    epochs=200,

)


assert training["final_loss"] < (
    training["initial_loss"]
)

print("PASS: Loss reduction")


assert abs(
    training["final_weight"] - 2
) < 0.02

print("PASS: Learned weight")


assert abs(
    training["final_bias"] - 1
) < 0.02

print("PASS: Learned bias")


losses = [

    item["loss"]

    for item in training["history"]

]

assert all(

    current <= previous + 1e-10

    for previous, current in zip(
        losses,
        losses[1:],
    )

)

print("PASS: Consistent loss reduction")


print(
    "Initial loss:",
    round(training["initial_loss"], 6),
)

print(
    "Final loss:",
    round(training["final_loss"], 6),
)

print(
    "Learned weight:",
    round(training["final_weight"], 6),
)

print(
    "Learned bias:",
    round(training["final_bias"], 6),
)


print("\n" + "=" * 60)
print("INVALID INPUT TESTS")
print("=" * 60)


invalid_tests = [

    (
        "Invalid network dimensions",

        lambda: simulate_neural_network(
            inputs=[1, 2],
            weights=[[[1]]],
            biases=[[0]],
        ),
    ),

    (
        "Invalid clustering coordinates",

        lambda: simulate_kmeans(
            points=[[1, 2, 3]],
            initial_centroids=[[0, 0]],
        ),
    ),

    (
        "Invalid regression dataset",

        lambda: simulate_linear_regression(
            x=[1, 2, 3],
            y=[1, 2],
        ),
    ),

]


for name, function in invalid_tests:

    try:

        function()

    except ValueError:

        print(
            "PASS:",
            name,
            "rejected",
        )

    else:

        raise AssertionError(
            f"{name} was accepted."
        )


assert all(

    result["additional_ai_calls"] == 0

    for result in [
        network,
        clustering,
        training,
    ]

)

print("\nPASS: Zero additional AI calls")

print(
    "\nALL ML SIMULATION TESTS PASSED"
)
