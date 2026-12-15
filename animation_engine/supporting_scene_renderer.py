
"""
Reusable supporting scene animations.

Adds topic-specific visual objects to educational
scenes 1, 2, 4, 5 and 6.
"""

import numpy as np

from manim import *

from animation_engine.visual_objects.registry import (
    create_visual_object,
)

from animation_engine.visual_objects.selector import (
    select_visual_objects,
)

from animation_engine.visual_objects.composition import (
    compose_visual_objects,
)


class SupportingSceneRenderer:

    def __init__(self, scene):

        self.scene = scene
        self.package = scene.package
        self.number = scene.scene_number

        self.engine = self.package["specialized_engine"]
        self.model = self.package["specialized_model"]

        self.duration = scene.target_duration

        self.visual_center = UP * 0.25

        self.visual_width = 3.5
        self.visual_height = 2.7

    def remaining(self):

        return max(
            0,
            self.duration - self.scene.renderer.time,
        )

    def play(self, *animations, seconds=0.6):

        available = self.remaining()

        frame = 1 / config.frame_rate

        if available < frame:
            return

        self.scene.play(
            *animations,
            run_time=max(
                frame,
                min(seconds, available),
            ),
        )

    def fit_visual(self, group):

        if group.width > self.visual_width:
            group.scale_to_fit_width(
                self.visual_width
            )

        if group.height > self.visual_height:
            group.scale_to_fit_height(
                self.visual_height
            )

        group.move_to(self.visual_center)

        return group

    def show_caption(self, lines):

        if not lines:
            return

        cards = VGroup(
            *[
                self.scene.create_card(
                    line,
                    color=BLUE,
                    font_size=25,
                )
                for line in lines
            ]
        )

        cards.arrange(DOWN, buff=0.12)

        if cards.height > 2.0:
            cards.scale_to_fit_height(2.0)

        if cards.width > 3.8:
            cards.scale_to_fit_width(3.8)

        cards.move_to(DOWN * 2.35)

        available = self.remaining()

        for card in cards:

            self.play(
                FadeIn(card, shift=UP * 0.08),
                seconds=min(
                    0.4,
                    available / max(len(cards), 1),
                ),
            )

    # =====================================
    # FREE FALL
    # =====================================

    def render_free_fall(self):

        ground = create_visual_object(
            "ground"
        )["group"]

        ball = create_visual_object(
            "ball"
        )["group"]

        ground.move_to(DOWN * 1.0)

        start = UP * 1.2
        end = ground.get_top() + UP * 0.18

        ball.move_to(start)

        path = DashedLine(
            start,
            end,
            color=GREY,
        )

        gravity = Arrow(
            RIGHT * 0.8 + UP * 0.8,
            RIGHT * 0.8 + DOWN * 0.4,
            buff=0,
            color=YELLOW,
        )

        label = Text(
            "g = 9.81 m/s²",
            font_size=20,
            color=YELLOW,
        ).next_to(gravity, RIGHT, buff=0.1)

        visual = VGroup(
            ground,
            path,
            gravity,
            label,
            ball,
        )

        self.fit_visual(visual)

        self.play(
            FadeIn(ground),
            Create(path),
            FadeIn(ball),
            seconds=0.5,
        )

        if self.number in (2, 4):

            self.play(
                GrowArrow(gravity),
                FadeIn(label),
            )

            self.play(
                Indicate(ball),
                seconds=0.7,
            )

        else:

            self.play(
                GrowArrow(gravity),
                FadeIn(label),
            )

            self.play(
                ball.animate.move_to(
                    ground.get_top()
                    + UP * ball.height / 2
                ),
                seconds=1.6,
            )

    # =====================================
    # MOLECULAR STRUCTURES
    # =====================================

    def render_molecule(self):

        from animation_engine.visual_objects.molecule_registry import (
            get_molecule_definition,
        )

        if self.model == "methane":

            symbols = ["C", "H", "H", "H", "H"]

            positions = [
                ORIGIN,
                UP,
                DOWN,
                LEFT,
                RIGHT,
            ]

            connections = [
                (0, 1, 1),
                (0, 2, 1),
                (0, 3, 1),
                (0, 4, 1),
            ]

        else:

            definition = get_molecule_definition(
                self.model
            )

            # Explicit schematic layouts.
            # Supporting scenes remain 2D.

            layouts = {

                "water": (
                    ["O", "H", "H"],
                    [
                        ORIGIN,
                        LEFT * 0.9 + DOWN * 0.7,
                        RIGHT * 0.9 + DOWN * 0.7,
                    ],
                    [(0, 1, 1), (0, 2, 1)],
                ),

                "hydrogen": (
                    ["H", "H"],
                    [LEFT * 0.7, RIGHT * 0.7],
                    [(0, 1, 1)],
                ),

                "oxygen": (
                    ["O", "O"],
                    [LEFT * 0.7, RIGHT * 0.7],
                    [(0, 1, 2)],
                ),

                "nitrogen": (
                    ["N", "N"],
                    [LEFT * 0.7, RIGHT * 0.7],
                    [(0, 1, 3)],
                ),

                "carbon_dioxide": (
                    ["O", "C", "O"],
                    [LEFT * 1.1, ORIGIN, RIGHT * 1.1],
                    [(0, 1, 2), (1, 2, 2)],
                ),

                "hydrogen_chloride": (
                    ["H", "Cl"],
                    [LEFT * 0.7, RIGHT * 0.7],
                    [(0, 1, 1)],
                ),

            }

            symbols, positions, connections = (
                layouts[self.model]
            )

        atoms = VGroup()

        for symbol, position in zip(
            symbols, positions
        ):

            atom = create_visual_object(
                "atom",
                {
                    "symbol": symbol,
                    "radius": 0.30,
                },
            )["group"]

            atom.move_to(position)

            atoms.add(atom)

        bonds = VGroup()

        for first, second, order in connections:

            start = atoms[first].get_center()
            end = atoms[second].get_center()

            direction = end - start
            direction /= np.linalg.norm(direction)

            normal = np.array([
                -direction[1],
                direction[0],
                0,
            ])

            for index in range(order):

                offset = (
                    index - (order - 1) / 2
                ) * 0.09 * normal

                bond = Line(
                    start + offset,
                    end + offset,
                    color=GREY_B,
                    stroke_width=4,
                )

                bonds.add(bond)

        note = Text(
            "2D structural schematic",
            font_size=18,
            color=GREY_A,
        )

        note.next_to(atoms, DOWN, buff=0.25)

        visual = VGroup(bonds, atoms, note)

        self.fit_visual(visual)

        final_positions = [
            atom.get_center().copy()
            for atom in atoms
        ]

        if self.number in (1, 5):

            center = atoms.get_center()

            for atom in atoms:

                atom.move_to(
                    center
                    + (atom.get_center() - center)
                    * 1.25
                )

        self.play(
            FadeIn(atoms),
            FadeIn(note),
        )

        if self.number in (1, 5):

            self.play(
                *[
                    atom.animate.move_to(position)
                    for atom, position in zip(
                        atoms, final_positions
                    )
                ],
                seconds=1.0,
            )

        self.play(
            FadeIn(bonds),
            seconds=0.6,
        )

        self.scene.bring_to_front(atoms)

        if self.number == 2:

            for atom in atoms:

                self.play(
                    Indicate(atom),
                    seconds=0.4,
                )

        elif self.number == 4:

            self.play(
                Indicate(bonds),
                seconds=0.8,
            )

        elif self.number == 6:

            self.play(
                Indicate(atoms),
                seconds=0.8,
            )

    # =====================================
    # K-MEANS CLUSTERING
    # =====================================

    def render_kmeans(self):

        points = np.array([
            [0, 0],
            [0, 1],
            [1, 0],
            [1, 1],
            [8, 8],
            [8, 9],
            [9, 8],
            [9, 9],
        ], dtype=float)

        centroids = np.array([
            [0, 0],
            [8, 8],
        ], dtype=float)

        axes = Axes(
            x_range=[-1, 10, 2],
            y_range=[-1, 10, 2],
            x_length=2.6,
            y_length=2.6,
            tips=False,
        )

        dots = VGroup(
            *[
                Dot(
                    axes.c2p(*point),
                    radius=0.075,
                    color=WHITE,
                )
                for point in points
            ]
        )

        centers = VGroup(
            *[
                Star(
                    n=5,
                    outer_radius=0.14,
                    color=YELLOW,
                    fill_opacity=1,
                ).move_to(
                    axes.c2p(*point)
                )
                for point in centroids
            ]
        )

        visual = VGroup(
            axes,
            dots,
            centers,
        )

        self.fit_visual(visual)

        self.play(
            Create(axes),
            FadeIn(dots),
            seconds=0.6,
        )

        self.play(
            FadeIn(centers),
            seconds=0.4,
        )

        distances = np.linalg.norm(
            points[:, None, :]
            - centroids[None, :, :],
            axis=2,
        )

        assignments = np.argmin(
            distances,
            axis=1,
        )

        colors = [BLUE, GREEN]

        if self.number == 4:

            point_index = 3

            distance_lines = VGroup(
                *[
                    DashedLine(
                        dots[point_index].get_center(),
                        center.get_center(),
                        color=colors[index],
                    )
                    for index, center in enumerate(
                        centers
                    )
                ]
            )

            self.play(
                Create(distance_lines),
                seconds=0.7,
            )

        self.play(
            *[
                dot.animate.set_color(
                    colors[assignment]
                )
                for dot, assignment in zip(
                    dots, assignments
                )
            ],
            seconds=0.7,
        )

        if self.number in (1, 5, 6):

            new_centroids = np.array([
                points[assignments == index].mean(
                    axis=0
                )
                for index in range(2)
            ])

            self.play(
                *[
                    center.animate.move_to(
                        axes.c2p(*point)
                    )
                    for center, point in zip(
                        centers, new_centroids
                    )
                ],
                seconds=1.2,
            )

        elif self.number == 2:

            self.play(
                Indicate(centers),
                seconds=0.8,
            )

    # =====================================
    # GRADIENT DESCENT
    # =====================================

    def render_gradient_descent(self):

        axes = Axes(
            x_range=[-2, 2, 1],
            y_range=[0, 4, 1],
            x_length=3.0,
            y_length=2.3,
            tips=False,
        )

        curve = axes.plot(
            lambda x: x ** 2,
            x_range=[-2, 2],
            color=BLUE,
        )

        x = 1.4
        y = 1.1
        learning_rate = 0.15

        marker = Dot(
            axes.c2p(
                np.hypot(x, y),
                x*x + y*y,
            ),
            color=YELLOW,
            radius=0.10,
        )

        minimum = Dot(
            axes.c2p(0, 0),
            color=GREEN,
            radius=0.09,
        )

        label = Text(
            "Loss along descent direction",
            font_size=18,
        ).next_to(axes, DOWN, buff=0.1)

        visual = VGroup(
            axes,
            curve,
            marker,
            minimum,
            label,
        )

        self.fit_visual(visual)

        self.play(
            Create(axes),
            Create(curve),
            FadeIn(marker),
            FadeIn(minimum),
            FadeIn(label),
            seconds=0.7,
        )

        if self.number == 2:

            self.play(
                Indicate(marker),
                seconds=0.5,
            )

            self.play(
                Indicate(minimum),
                seconds=0.5,
            )

        else:

            steps = 12 if self.number == 5 else 4

            for _ in range(steps):

                x -= learning_rate * 2 * x
                y -= learning_rate * 2 * y

                self.play(
                    marker.animate.move_to(
                        axes.c2p(
                            np.hypot(x, y),
                            x*x + y*y,
                        )
                    ),
                    seconds=0.18,
                )

    # =====================================
    # EXISTING OBJECT LIBRARY FALLBACK
    # =====================================

    def render_registered_objects(self):

        selection = select_visual_objects(
            topic=self.package["topic"],
            narration=self.scene.scene_data[
                "narration"
            ],
            max_objects=4,
        )

        composition = compose_visual_objects(
            selection,
            layout="grid",
        )

        if composition["status"] != (
            "composition_ready"
        ):

            return False

        group = composition["group"]

        self.fit_visual(group)

        self.play(
            FadeIn(group),
            seconds=0.6,
        )

        for item in composition["objects"]:

            self.play(
                Indicate(item["group"]),
                seconds=0.5,
            )

        return True

    # =====================================
    # AUTOMATIC VISUAL ROUTING
    # =====================================

    def render(self):

        self.scene.create_header(
            self.scene.scene_config["title"]
        )

        strategy = "registered_objects"

        if (
            self.engine == "physics"
            and self.model == "free_fall"
        ):

            strategy = "free_fall"
            self.render_free_fall()

        elif (
            self.engine == "molecular_structure"
            or (
                self.engine == "stem_3d"
                and self.model in ("water", "methane")
            )
        ):

            strategy = "molecular_structure"
            self.render_molecule()

        elif (
            self.engine == "machine_learning"
            and self.model == "kmeans"
        ):

            strategy = "kmeans"
            self.render_kmeans()

        elif (
            self.engine == "stem_3d"
            and self.model == "gradient_descent"
        ):

            strategy = "gradient_descent"
            self.render_gradient_descent()

        else:

            rendered = self.render_registered_objects()

            if not rendered:

                print(
                    "[SUPPORTING VISUAL] "
                    "Text fallback:",
                    self.model,
                )

                self.scene.show_cards(
                    self.scene.scene_config["lines"]
                )

                return

        self.show_caption(
            self.scene.scene_config["lines"]
        )

        print(
            "[SUPPORTING VISUAL] SUCCESS",
            "| Scene:", self.number,
            "| Engine:", self.engine,
            "| Model:", self.model,
            "| Strategy:", strategy,
            "| Additional AI calls: 0",
        )
