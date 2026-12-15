
"""
Reusable Machine Learning Simulation Engine.

Provides deterministic numerical calculations
for educational AI/ML animations.

No additional LLM calls are required.
"""

import numpy as np


# ==========================================
# 1. Activation functions
# ==========================================

def sigmoid(values):

    values = np.asarray(
        values,
        dtype=float,
    )

    values = np.clip(
        values,
        -500,
        500,
    )

    return 1.0 / (
        1.0 + np.exp(-values)
    )


def relu(values):

    return np.maximum(
        0,
        np.asarray(values, dtype=float),
    )


def apply_activation(values, activation):

    if activation == "sigmoid":

        return sigmoid(values)

    if activation == "relu":

        return relu(values)

    if activation == "linear":

        return values

    raise ValueError(
        f"Unsupported activation: {activation}"
    )


# ==========================================
# 2. Neural network forward propagation
# ==========================================

def simulate_neural_network(
    inputs,
    weights,
    biases,
    activations=None,
):

    current = np.asarray(
        inputs,
        dtype=float,
    )

    if (
        current.ndim != 1
        or current.size == 0
        or not np.all(np.isfinite(current))
    ):

        raise ValueError(
            "Invalid neural network inputs."
        )

    if (
        len(weights) == 0
        or len(weights) != len(biases)
    ):

        raise ValueError(
            "Weights and biases must match."
        )

    if activations is None:

        activations = [
            "sigmoid"
        ] * len(weights)

    if len(activations) != len(weights):

        raise ValueError(
            "Activation count mismatch."
        )

    original_inputs = current.tolist()

    layers = []

    layer_sizes = [
        len(current)
    ]

    for index, (weight, bias, activation) in (
        enumerate(
            zip(
                weights,
                biases,
                activations,
            ),
            start=1,
        )
    ):

        weight = np.asarray(
            weight,
            dtype=float,
        )

        bias = np.asarray(
            bias,
            dtype=float,
        )

        if (
            weight.ndim != 2
            or weight.shape[0] != len(current)
            or weight.shape[1] == 0
        ):

            raise ValueError(
                f"Invalid weight shape at layer {index}"
            )

        if bias.shape != (
            weight.shape[1],
        ):

            raise ValueError(
                f"Invalid bias shape at layer {index}"
            )

        if (
            not np.all(np.isfinite(weight))
            or not np.all(np.isfinite(bias))
        ):

            raise ValueError(
                "Weights and biases must be finite."
            )

        weighted_sum = (
            current @ weight + bias
        )

        output = apply_activation(
            weighted_sum,
            activation,
        )

        if (
            not np.all(np.isfinite(weighted_sum))
            or not np.all(np.isfinite(output))
        ):

            raise ValueError(
                "Non-finite network calculation."
            )

        layers.append({

            "layer_number": index,

            "inputs": current.tolist(),

            "weights": weight.tolist(),

            "biases": bias.tolist(),

            "weighted_sums":
                weighted_sum.tolist(),

            "activation": activation,

            "outputs": output.tolist(),

        })

        current = output

        layer_sizes.append(
            len(current)
        )

    return {

        "status": "simulation_ready",

        "model": "neural_network",

        "inputs": original_inputs,

        "layer_sizes": layer_sizes,

        "layers": layers,

        "prediction": current.tolist(),

        "data_source": "python_calculation",

        "additional_ai_calls": 0,

    }


# ==========================================
# 3. K-Means clustering
# ==========================================

def simulate_kmeans(
    points,
    initial_centroids,
    max_iterations=20,
    tolerance=0.0001,
):

    points = np.asarray(
        points,
        dtype=float,
    )

    centroids = np.asarray(
        initial_centroids,
        dtype=float,
    ).copy()

    if (
        points.ndim != 2
        or points.shape[1] != 2
        or len(points) < 2
        or not np.all(np.isfinite(points))
    ):

        raise ValueError(
            "Points must contain finite 2D coordinates."
        )

    if (
        centroids.ndim != 2
        or centroids.shape[1] != 2
        or len(centroids) < 1
        or len(centroids) > len(points)
        or not np.all(np.isfinite(centroids))
    ):

        raise ValueError(
            "Invalid initial centroids."
        )

    if (
        type(max_iterations) is not int
        or not 1 <= max_iterations <= 100
    ):

        raise ValueError(
            "Invalid iteration count."
        )

    if (
        isinstance(tolerance, bool)
        or not np.isfinite(tolerance)
        or tolerance <= 0
    ):

        raise ValueError(
            "Invalid tolerance."
        )

    cluster_count = len(centroids)

    original_centroids = centroids.copy()

    history = []

    converged = False

    for iteration in range(
        1,
        max_iterations + 1,
    ):

        distances = np.linalg.norm(

            points[:, None, :]
            - centroids[None, :, :],

            axis=2,

        )

        labels = np.argmin(
            distances,
            axis=1,
        )

        new_centroids = centroids.copy()

        for cluster in range(
            cluster_count
        ):

            members = points[
                labels == cluster
            ]

            if len(members) > 0:

                new_centroids[cluster] = (
                    members.mean(axis=0)
                )

        shift = float(

            np.max(

                np.linalg.norm(

                    new_centroids - centroids,

                    axis=1,

                )

            )

        )

        inertia = float(

            np.sum(

                (
                    points
                    - new_centroids[labels]
                ) ** 2

            )

        )

        history.append({

            "iteration": iteration,

            "centroids_before":
                centroids.tolist(),

            "assignments":
                labels.tolist(),

            "centroids_after":
                new_centroids.tolist(),

            "centroid_shift": shift,

            "inertia": inertia,

        })

        centroids = new_centroids

        if shift <= tolerance:

            converged = True

            break

    final_distances = np.linalg.norm(

        points[:, None, :]
        - centroids[None, :, :],

        axis=2,

    )

    final_labels = np.argmin(
        final_distances,
        axis=1,
    )

    return {

        "status": "simulation_ready",

        "model": "kmeans",

        "points": points.tolist(),

        "cluster_count": cluster_count,

        "initial_centroids":
            original_centroids.tolist(),

        "final_centroids":
            centroids.tolist(),

        "final_assignments":
            final_labels.tolist(),

        "iterations": history,

        "iteration_count": len(history),

        "converged": converged,

        "data_source": "python_calculation",

        "additional_ai_calls": 0,

    }


# ==========================================
# 4. Linear regression training
# ==========================================

def simulate_linear_regression(
    x,
    y,
    learning_rate=0.01,
    epochs=20,
    initial_weight=0.0,
    initial_bias=0.0,
):

    x = np.asarray(
        x,
        dtype=float,
    )

    y = np.asarray(
        y,
        dtype=float,
    )

    if (
        x.ndim != 1
        or y.ndim != 1
        or len(x) != len(y)
        or len(x) < 2
        or not np.all(np.isfinite(x))
        or not np.all(np.isfinite(y))
    ):

        raise ValueError(
            "Invalid training dataset."
        )

    if (
        isinstance(learning_rate, bool)
        or not np.isfinite(learning_rate)
        or learning_rate <= 0
    ):

        raise ValueError(
            "Invalid learning rate."
        )

    if (
        type(epochs) is not int
        or not 1 <= epochs <= 500
    ):

        raise ValueError(
            "Invalid epoch count."
        )

    weight = float(initial_weight)

    bias = float(initial_bias)

    if not np.all(
        np.isfinite([weight, bias])
    ):

        raise ValueError(
            "Invalid initial parameters."
        )

    history = []

    for epoch in range(epochs + 1):

        predictions = (
            weight * x + bias
        )

        errors = predictions - y

        loss = float(
            np.mean(errors ** 2)
        )

        if not np.isfinite(loss):

            raise ValueError(
                "Training diverged."
            )

        history.append({

            "epoch": epoch,

            "weight": weight,

            "bias": bias,

            "loss": loss,

            "predictions":
                predictions.tolist(),

        })

        if epoch == epochs:

            break

        weight_gradient = float(
            2 * np.mean(errors * x)
        )

        bias_gradient = float(
            2 * np.mean(errors)
        )

        weight -= (
            learning_rate
            * weight_gradient
        )

        bias -= (
            learning_rate
            * bias_gradient
        )

    return {

        "status": "simulation_ready",

        "model": "linear_regression",

        "x": x.tolist(),

        "y": y.tolist(),

        "learning_rate": learning_rate,

        "epochs": epochs,

        "history": history,

        "initial_loss":
            history[0]["loss"],

        "final_loss":
            history[-1]["loss"],

        "final_weight": weight,

        "final_bias": bias,

        "data_source": "python_calculation",

        "additional_ai_calls": 0,

    }
