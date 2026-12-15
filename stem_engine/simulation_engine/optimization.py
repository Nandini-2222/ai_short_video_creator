"""
Optimization Simulation Engine

Provides mathematical optimization algorithms
for educational animations without external AI models.
"""

import math


def simulate_gradient_descent(
    initial_x=2.5,
    learning_rate=0.2,
    max_iterations=30,
    tolerance=0.001,
):
    """
    Simulate gradient descent for the objective:

        f(x) = x ** 2

    Gradient:

        f'(x) = 2 * x
    """

    # 1. Validate input parameters

    if not all(
        math.isfinite(value)
        for value in (
            initial_x,
            learning_rate,
            tolerance,
        )
    ):
        raise ValueError("Inputs must be finite numbers.")

    if not 0 < learning_rate < 1:
        raise ValueError(
            "Learning rate must be between 0 and 1."
        )

    if (
        not isinstance(max_iterations, int)
        or max_iterations <= 0
    ):
        raise ValueError(
            "Maximum iterations must be a positive integer."
        )

    if tolerance <= 0:
        raise ValueError(
            "Tolerance must be greater than zero."
        )

    # 2. Define the objective function

    def objective(x):
        return x ** 2

    # 3. Define the gradient

    def gradient(x):
        return 2 * x

    # 4. Initialize simulation

    x = float(initial_x)

    initial_loss = objective(x)

    steps = []

    converged = False

    # 5. Perform gradient descent

    for iteration in range(max_iterations + 1):

        loss = objective(x)

        current_gradient = gradient(x)

        steps.append({
            "iteration": iteration,
            "x": round(x, 8),
            "loss": round(loss, 8),
            "gradient": round(current_gradient, 8),
        })

        # Check convergence

        if abs(current_gradient) <= tolerance:
            converged = True
            break

        if iteration == max_iterations:
            break

        # Update the position using gradient descent

        x = x - learning_rate * current_gradient

    # 6. Calculate final results

    final_loss = objective(x)

    if initial_loss > 0:
        loss_reduction = (
            (initial_loss - final_loss)
            / initial_loss
        ) * 100
    else:
        loss_reduction = 0.0

    # 7. Return structured simulation data

    return {
        "status": "success",

        "simulation_type": "gradient_descent",

        "parameters": {
            "initial_x": initial_x,
            "learning_rate": learning_rate,
            "max_iterations": max_iterations,
            "tolerance": tolerance,
        },

        "results": {
            "initial_x": initial_x,
            "final_x": round(x, 8),
            "initial_loss": round(initial_loss, 8),
            "final_loss": round(final_loss, 8),
            "iterations": len(steps) - 1,
            "converged": converged,
            "loss_reduction_percent": round(
                loss_reduction, 6
            ),
        },

        "steps": steps,
    }