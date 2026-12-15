
"""
Combined AI/ML Dynamic Animation Renderer.

Uses actual numerical results from the
Machine Learning Simulation Engine.
"""

import math
import numpy as np

from manim import *

from stem_engine.simulation_engine.machine_learning import (
    simulate_neural_network,
    simulate_kmeans,
    simulate_linear_regression,
)


COLORS = [
    "#60A5FA",
    "#FACC15",
    "#22C55E",
    "#F472B6",
]


# ==========================================
# Shared rendering utilities
# ==========================================

def make_text(
    content,
    font_size=24,
    color=WHITE,
    max_width=3.8,
):

    result = Text(
        str(content),
        font_size=font_size,
        color=color,
    )

    if result.width > max_width:
        result.scale_to_fit_width(max_width)

    return result


class RenderContext:

    def __init__(
        self,
        scene,
        title,
        duration,
    ):

        self.scene = scene
        self.duration = duration
        self.fps = float(config.frame_rate)
        self.start = scene.renderer.time

        self.total_frames = round(
            duration * self.fps
        )

        self.title = make_text(
            title,
            font_size=34,
            color=BLUE,
        ).to_edge(UP, buff=0.35)

        self.stage = make_text(
            "Initialization",
            color=YELLOW,
        ).next_to(
            self.title,
            DOWN,
            buff=0.30,
        )

        self.info = make_text(
            "",
            font_size=21,
        ).move_to(DOWN * 2.35)

        self.footer = make_text(
            "Calculated using Python and NumPy",
            font_size=15,
            color=GREY_B,
        ).to_edge(DOWN, buff=0.25)

        scene.add(
            self.title,
            self.stage,
            self.info,
            self.footer,
        )

    def set_stage(self, label):

        self.stage.become(
            make_text(
                label,
                color=YELLOW,
            ).next_to(
                self.title,
                DOWN,
                buff=0.30,
            )
        )

        print("[ML STAGE]", label)

    def set_info(self, content):

        self.info.become(
            make_text(
                content,
                font_size=21,
            ).move_to(DOWN * 2.35)
        )

    def remaining_frames(self, fraction):

        target = round(
            self.total_frames * fraction
        )

        elapsed = round(
            (self.scene.renderer.time - self.start)
            * self.fps
        )

        return max(0, target - elapsed)

    def play_until(self, fraction, *animations):

        frames = self.remaining_frames(
            fraction
        )

        if frames <= 0:
            raise ValueError(
                "Animation frame budget exhausted."
            )

        self.scene.play(
            *animations,
            run_time=frames / self.fps,
        )

    def finish(self, fraction=1.0):

        frames = self.remaining_frames(
            fraction
        )

        if frames > 0:
            self.scene.wait(
                frames / self.fps
            )


# ==========================================
# 1. Neural network renderer
# ==========================================

def render_neural_network(ctx):

    scene = ctx.scene

    result = simulate_neural_network(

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

    layer_sizes = result["layer_sizes"]

    values = [
        result["inputs"],
        *[
            layer["outputs"]
            for layer in result["layers"]
        ],
    ]

    layers = []
    labels = VGroup()
    nodes = VGroup()
    edges = VGroup()
    edge_layers = []

    x_positions = np.linspace(
        -1.35,
        1.35,
        len(layer_sizes),
    )

    layer_names = [
        "Input",
        "Hidden",
        "Output",
    ]

    for layer_index, size in enumerate(
        layer_sizes
    ):

        current_layer = []

        for index in range(size):

            y = (
                0.40
                + ((size - 1) / 2 - index)
                * 0.85
            )

            position = np.array([
                x_positions[layer_index],
                y,
                0,
            ])

            node = Circle(
                radius=0.27,
                stroke_color=COLORS[layer_index],
                stroke_width=2,
                fill_color=COLORS[layer_index],
                fill_opacity=0.15,
            ).move_to(position)

            value_label = make_text(
                f"{values[layer_index][index]:.2f}"
                if layer_index == 0
                else "?",
                font_size=18,
                max_width=0.43,
            ).move_to(position)

            group = VGroup(
                node,
                value_label,
            )

            current_layer.append({
                "group": group,
                "circle": node,
                "label": value_label,
                "position": position,
            })

            nodes.add(group)

        layer_label = make_text(
            layer_names[layer_index],
            font_size=19,
            max_width=1.10,
        ).move_to(
            np.array([
                x_positions[layer_index],
                1.85,
                0,
            ])
        )

        labels.add(layer_label)
        layers.append(current_layer)

    for index in range(len(layers) - 1):

        connections = []

        for source in layers[index]:

            for target in layers[index + 1]:

                line = Line(
                    source["position"],
                    target["position"],
                    buff=0.27,
                    color=GREY_B,
                    stroke_width=1.5,
                    stroke_opacity=0.6,
                )

                edges.add(line)
                connections.append(line)

        edge_layers.append(connections)

    ctx.set_stage("Input data")

    ctx.set_info(
        "Input values: 0.8 and 0.4"
    )

    ctx.play_until(
        0.15,
        FadeIn(edges),
        FadeIn(nodes),
        FadeIn(labels),
    )

    ctx.finish(0.20)

    for index, connections in enumerate(
        edge_layers
    ):

        ctx.set_stage(
            "Hidden layer processing"
            if index == 0
            else "Output layer processing"
        )

        ctx.set_info(
            "Weighted sum + bias + activation"
        )

        signals = VGroup()
        movements = []

        for line in connections:

            signal = Dot(
                line.get_start(),
                radius=0.055,
                color=YELLOW,
            )

            signals.add(signal)

            movements.append(
                MoveAlongPath(
                    signal,
                    line,
                    rate_func=linear,
                )
            )

        scene.add(signals)

        movement_end = (
            0.40 if index == 0 else 0.72
        )

        ctx.play_until(
            movement_end,
            *movements,
        )

        scene.remove(signals)

        updates = []

        for node_index, node in enumerate(
            layers[index + 1]
        ):

            value = values[
                index + 1
            ][node_index]

            replacement = make_text(
                f"{value:.2f}",
                font_size=18,
                max_width=0.43,
            ).move_to(
                node["position"]
            )

            updates.extend([

                Transform(
                    node["label"],
                    replacement,
                ),

                node["circle"].animate.set_fill(
                    COLORS[index + 1],
                    opacity=0.65,
                ),

            ])

        ctx.play_until(
            0.52 if index == 0 else 0.84,
            *updates,
        )

    prediction = result["prediction"][0]

    ctx.set_stage("Final prediction")

    ctx.set_info(
        f"Calculated output: {prediction:.6f}"
    )

    ctx.play_until(
        0.92,
        Indicate(
            layers[-1][0]["group"],
            color=GREEN,
            scale_factor=1.15,
        ),
    )

    ctx.finish()

    return {
        "model": "neural_network",
        "layer_sizes": layer_sizes,
        "prediction": prediction,
    }


# ==========================================
# 2. K-Means clustering renderer
# ==========================================

def render_kmeans(ctx):

    scene = ctx.scene

    result = simulate_kmeans(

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

    axes = Axes(
        x_range=[-1, 10, 2],
        y_range=[-1, 10, 2],
        x_length=3.4,
        y_length=3.6,
        tips=False,
        axis_config={
            "color": GREY_B,
            "include_numbers": False,
        },
    ).move_to(UP * 0.25)

    def position(point):

        return axes.c2p(
            point[0],
            point[1],
        )

    dots = VGroup(*[

        Dot(
            position(point),
            radius=0.065,
            color=WHITE,
        )

        for point in result["points"]

    ])

    centers = VGroup()

    for index, centroid in enumerate(
        result["initial_centroids"]
    ):

        marker = VGroup(

            Line(
                LEFT * 0.10,
                RIGHT * 0.10,
                stroke_width=4,
                color=COLORS[index],
            ),

            Line(
                DOWN * 0.10,
                UP * 0.10,
                stroke_width=4,
                color=COLORS[index],
            ),

        ).move_to(position(centroid))

        centers.add(marker)

    legend = VGroup(

        make_text(
            "Dots: Data points",
            font_size=17,
        ),

        make_text(
            "Crosses: Cluster centroids",
            font_size=17,
        ),

    ).arrange(
        DOWN,
        buff=0.10,
    ).move_to(DOWN * 3.05)

    ctx.set_stage("Initialize centroids")

    ctx.set_info(
        "8 data points | 2 clusters"
    )

    ctx.play_until(
        0.20,
        Create(axes),
        FadeIn(dots),
        FadeIn(centers),
        FadeIn(legend),
    )

    history = result["iterations"]

    iteration_count = len(history)

    for index, item in enumerate(history):

        start = (
            0.20 + 0.65
            * index / iteration_count
        )

        end = (
            0.20 + 0.65
            * (index + 1) / iteration_count
        )

        middle = (
            start + (end - start) * 0.45
        )

        ctx.set_stage(
            f"Iteration {item['iteration']}: Assign"
        )

        ctx.set_info(
            "Assign points to nearest centroid"
        )

        assignments = [

            dot.animate.set_color(
                COLORS[cluster]
            )

            for dot, cluster in zip(
                dots,
                item["assignments"],
            )

        ]

        ctx.play_until(
            middle,
            *assignments,
        )

        ctx.set_stage(
            f"Iteration {item['iteration']}: Update"
        )

        ctx.set_info(
            "Recalculate cluster means"
        )

        movements = [

            marker.animate.move_to(
                position(centroid)
            )

            for marker, centroid in zip(
                centers,
                item["centroids_after"],
            )

        ]

        ctx.play_until(
            end,
            *movements,
        )

    ctx.set_stage(
        "Clusters converged"
        if result["converged"]
        else "Iterations completed"
    )

    ctx.set_info(
        f"Completed in {iteration_count} iterations"
    )

    ctx.play_until(
        0.94,
        *[
            dot.animate.set_color(
                COLORS[cluster]
            )

            for dot, cluster in zip(
                dots,
                result["final_assignments"],
            )
        ],
    )

    ctx.finish()

    return {
        "model": "kmeans",
        "iteration_count": iteration_count,
        "final_centroids":
            result["final_centroids"],
        "converged": result["converged"],
    }


# ==========================================
# 3. Linear regression training renderer
# ==========================================

def render_linear_regression(ctx):

    scene = ctx.scene

    result = simulate_linear_regression(

        x=[0, 1, 2, 3, 4],

        y=[1, 3, 5, 7, 9],

        learning_rate=0.05,

        epochs=200,
    )

    axes = Axes(
        x_range=[0, 5, 1],
        y_range=[-1, 11, 2],
        x_length=3.4,
        y_length=3.6,
        tips=False,
        axis_config={
            "color": GREY_B,
            "include_numbers": False,
        },
    ).move_to(UP * 0.25)

    dots = VGroup(*[

        Dot(
            axes.c2p(x, y),
            radius=0.065,
            color=BLUE,
        )

        for x, y in zip(
            result["x"],
            result["y"],
        )

    ])

    history = result["history"]

    def create_line(item):

        weight = item["weight"]
        bias = item["bias"]

        return Line(

            axes.c2p(0, bias),

            axes.c2p(
                4,
                weight * 4 + bias,
            ),

            color=GREEN,
            stroke_width=3,
        )

    line = create_line(history[0])

    metrics = make_text(
        "Weight: 0.00 | Bias: 0.00",
        font_size=20,
    ).move_to(DOWN * 2.80)

    ctx.set_stage("Initialize model")

    ctx.set_info(
        f"Initial loss: {result['initial_loss']:.4f}"
    )

    ctx.play_until(
        0.20,
        Create(axes),
        FadeIn(dots),
        Create(line),
        FadeIn(metrics),
    )

    # Sample the actual training history
    # instead of rendering all 200 epochs.

    indices = [
        1, 2, 5, 10, 20,
        40, 80, 120, 160, 200,
    ]

    for index, epoch in enumerate(indices):

        item = history[epoch]

        ctx.set_stage(
            f"Training epoch {epoch}"
        )

        new_metrics = make_text(

            f"Weight: {item['weight']:.3f}"
            f" | Bias: {item['bias']:.3f}",

            font_size=20,

        ).move_to(DOWN * 2.80)

        new_info = make_text(

            f"Loss: {item['loss']:.6f}",

            font_size=21,

        ).move_to(DOWN * 2.35)

        boundary = (
            0.20
            + 0.65 * (index + 1)
            / len(indices)
        )

        ctx.play_until(

            boundary,

            Transform(
                line,
                create_line(item),
            ),

            Transform(
                metrics,
                new_metrics,
            ),

            Transform(
                ctx.info,
                new_info,
            ),

        )

    ctx.set_stage("Training completed")

    ctx.set_info(
        f"Final loss: {result['final_loss']:.6f}"
    )

    ctx.play_until(
        0.94,
        Indicate(
            line,
            color=YELLOW,
            scale_factor=1.0,
        ),
    )

    ctx.finish()

    return {
        "model": "linear_regression",
        "epochs": result["epochs"],
        "initial_loss": result["initial_loss"],
        "final_loss": result["final_loss"],
        "final_weight": result["final_weight"],
        "final_bias": result["final_bias"],
    }


# ==========================================
# Shared model routing
# ==========================================

MODEL_RENDERERS = {

    "neural_network": (
        "Artificial Neural Network",
        render_neural_network,
    ),

    "kmeans": (
        "K-Means Clustering",
        render_kmeans,
    ),

    "linear_regression": (
        "Linear Regression Training",
        render_linear_regression,
    ),

}


def render_ml_animation(
    scene,
    model,
    playback_duration=12.0,
):

    if model not in MODEL_RENDERERS:

        raise ValueError(
            f"Unsupported ML model: {model}"
        )

    if (
        isinstance(playback_duration, bool)
        or not isinstance(
            playback_duration,
            (int, float),
        )
        or not math.isfinite(playback_duration)
        or playback_duration < 8
    ):

        raise ValueError(
            "Duration must be at least 8 seconds."
        )

    title, renderer = MODEL_RENDERERS[model]

    ctx = RenderContext(
        scene,
        title,
        playback_duration,
    )

    result = renderer(ctx)

    duration = (
        scene.renderer.time - ctx.start
    )

    difference = (
        duration - playback_duration
    )

    if abs(difference) > 0.10:

        raise ValueError(
            f"Duration mismatch: {difference}"
        )

    report = {

        "status": "ml_render_completed",

        **result,

        "requested_duration":
            playback_duration,

        "rendered_duration":
            round(duration, 6),

        "duration_difference":
            round(difference, 6),

        "data_source":
            "python_calculation",

        "additional_ai_calls": 0,

    }

    print("\n[ML ANIMATION REPORT]")

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
