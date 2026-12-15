
"""
Deterministic educational knowledge for
specialized STEM animation models.
"""

from copy import deepcopy
from collections import Counter
import math

from animation_engine.visual_objects.molecule_registry import (
    get_molecule_definition,
    validate_molecule_definition,
)


def make_profile(
    title,
    introduction,
    components,
    mechanism,
    model,
    example,
    summary,
):

    return {
        "title": title,
        "introduction": introduction,
        "components": components,
        "mechanism": mechanism,
        "model": model,
        "example": example,
        "summary": summary,
    }


PHYSICS_PROFILES = {

    "free_fall": make_profile(
        "Free Fall",
        "Free fall describes motion under gravity alone.",
        [
            "Falling object",
            "Gravitational acceleration",
            "Initial height",
            "Ground surface",
        ],
        "The object accelerates downward under gravity. "
        "Its speed increases continuously as its height decreases. "
        "The simulation ignores air resistance.",
        [
            "h = h0 + v0*t - 0.5*g*t^2",
            "g = 9.81 m/s²",
        ],
        [
            "Initial height: 10 m",
            "Initial velocity: 0 m/s",
            f"Impact time: {math.sqrt(20 / 9.81):.2f} s",
            f"Impact speed: {math.sqrt(2 * 9.81 * 10):.2f} m/s",
        ],
        [
            "Gravity causes acceleration",
            "Speed increases during falling",
            "Air resistance is ignored",
        ],
    ),

    "projectile_motion": make_profile(
        "Projectile Motion",
        "Projectile motion combines horizontal and vertical movement.",
        [
            "Initial velocity",
            "Launch angle",
            "Gravity",
            "Parabolic trajectory",
        ],
        "The projectile moves forward while gravity changes "
        "its vertical velocity. It rises, reaches its maximum "
        "height, and returns to the ground along a curved path.",
        [
            "x = v*cos(theta)*t",
            "y = v*sin(theta)*t - 0.5*g*t^2",
        ],
        [
            "Launch speed: 10 m/s",
            "Launch angle: 45 degrees",
            f"Range: {100 / 9.81:.2f} m",
            f"Maximum height: {25 / 9.81:.2f} m",
            f"Flight time: {20 * math.sin(math.pi / 4) / 9.81:.2f} s",
        ],
        [
            "Horizontal velocity stays constant",
            "Gravity changes vertical velocity",
            "The ideal trajectory is parabolic",
        ],
    ),

    "circular_motion": make_profile(
        "Circular Motion",
        "Circular motion occurs when an object follows a circular path.",
        [
            "Moving object",
            "Center of rotation",
            "Radius",
            "Angular velocity",
        ],
        "The object moves around a fixed center. "
        "Its speed remains constant in uniform circular motion, "
        "but the direction of its velocity changes continuously.",
        [
            "v = r*omega",
            "a = r*omega^2",
        ],
        [
            "Radius: 2 m",
            "Angular speed: 1 rad/s",
            "Linear speed: 2 m/s",
            "Centripetal acceleration: 2 m/s²",
        ],
        [
            "Motion follows a circular path",
            "Velocity direction changes",
            "Acceleration points toward the center",
        ],
    ),

    "pendulum": make_profile(
        "Simple Pendulum",
        "A simple pendulum demonstrates oscillatory motion.",
        [
            "Fixed pivot",
            "Pendulum string",
            "Bob",
            "Gravity",
        ],
        "Gravity pulls the displaced bob toward its equilibrium "
        "position. The bob passes through the center and swings "
        "toward the opposite side in repeated oscillations.",
        [
            "T = 2*pi*sqrt(L/g)",
            "Small-angle approximation",
        ],
        [
            "Length: 2 m",
            "Initial angle: 10 degrees",
            f"Period: {2 * math.pi * math.sqrt(2 / 9.81):.2f} s",
        ],
        [
            "Motion repeats around equilibrium",
            "Period depends on length and gravity",
            "The model ignores damping",
        ],
    ),
}


ML_PROFILES = {

    "neural_network": make_profile(
        "Artificial Neural Network",
        "A neural network processes information through connected layers.",
        [
            "Two input neurons",
            "Three hidden neurons",
            "One output neuron",
            "Weights and biases",
        ],
        "Input values travel through weighted connections. "
        "Hidden neurons calculate weighted sums and apply "
        "sigmoid activation before passing values to the output.",
        [
            "z = sum(w*x) + b",
            "sigmoid(z) = 1/(1 + exp(-z))",
        ],
        [
            "Inputs: 0.8 and 0.4",
            "Layer sizes: 2, 3, 1",
            "Hidden weighted sums: 0.66, 0.21, 0.20",
            "Output: approximately 0.662",
        ],
        [
            "Neurons process weighted inputs",
            "Activation introduces nonlinearity",
            "This example demonstrates forward propagation",
        ],
    ),

    "kmeans": make_profile(
        "K-Means Clustering",
        "K-means groups similar data points into clusters.",
        [
            "Eight data points",
            "Two clusters",
            "Cluster centroids",
            "Distance measurement",
        ],
        "Each data point is assigned to its nearest centroid. "
        "The algorithm calculates the mean of each cluster "
        "and moves its centroid. This repeats until convergence.",
        [
            "Assign points to nearest centroid",
            "Centroid = mean of assigned points",
        ],
        [
            "K = 2",
            "Initial centers: (0,0), (8,8)",
            "Final centers: (0.5,0.5), (8.5,8.5)",
            "Four points in each cluster",
        ],
        [
            "K-means is unsupervised learning",
            "Centroids update iteratively",
            "Similar points form clusters",
        ],
    ),

    "linear_regression": make_profile(
        "Linear Regression",
        "Linear regression learns a relationship between numerical variables.",
        [
            "Input values",
            "Target values",
            "Weight and bias",
            "Prediction line",
        ],
        "The model starts with an initial prediction line. "
        "Gradient descent updates its weight and bias "
        "to reduce the difference between predictions and targets.",
        [
            "y_hat = w*x + b",
            "Loss = mean squared error",
        ],
        [
            "Inputs: 0, 1, 2, 3, 4",
            "Targets: 1, 3, 5, 7, 9",
            "Learning rate: 0.05",
            "Training epochs: 200",
            "Learned line: approximately y = 2*x + 1",
        ],
        [
            "Regression predicts numerical values",
            "Training minimizes prediction error",
            "Weight and bias define the line",
        ],
    ),

    "gradient_descent": make_profile(
        "Gradient Descent",
        "Gradient descent minimizes a mathematical loss function.",
        [
            "Two model parameters",
            "Loss surface",
            "Gradient",
            "Learning rate",
        ],
        "The marker starts on a curved loss surface. "
        "At each iteration, the parameters move opposite "
        "to the gradient, bringing the marker closer to the minimum.",
        [
            "L(x,y) = x^2 + y^2",
            "x_new = x - learning_rate*2*x",
            "y_new = y - learning_rate*2*y",
        ],
        [
            "Initial parameters: (1.4,1.1)",
            "Initial loss: 3.17",
            "Learning rate: 0.15",
            "Iterations: 12",
            f"Final loss: {3.17 * 0.7 ** 24:.6f}",
        ],
        [
            "Gradient identifies the direction of increase",
            "Updates move opposite to the gradient",
            "Loss approaches the minimum",
        ],
    ),
}


ENGINEERING_PROFILES = {

    "client_server": make_profile(
        "Client Server Architecture",
        "Client-server architecture enables communication between applications.",
        [
            "Client application",
            "Server",
            "Request",
            "Response",
        ],
        "The client sends a request to the server. "
        "The server processes the request and returns a response. "
        "The client receives the result and uses the returned information.",
        [
            "Client -> Request -> Server",
            "Server -> Response -> Client",
        ],
        [
            "A browser requests a web page",
            "The server processes the request",
            "The browser receives the response",
        ],
        [
            "Clients initiate requests",
            "Servers process requests",
            "Responses return to clients",
        ],
    ),

    "electrical_circuit": make_profile(
        "Electrical Circuit and Ohm's Law",
        "Ohm's law relates voltage, current and resistance.",
        [
            "Battery",
            "Resistor",
            "Switch",
            "Connecting wires",
        ],
        "An open switch interrupts the circuit, so current "
        "does not flow. Closing the switch completes the path "
        "and allows current through the resistor. Opening it stops current.",
        [
            "V = I*R",
            "I = V/R",
        ],
        [
            "Voltage: 6 V",
            "Resistance: 3 ohms",
            "Closed-switch current: 2 A",
            "Open-switch current: 0 A",
        ],
        [
            "Voltage drives current",
            "Resistance limits current",
            "A closed path permits current flow",
        ],
    ),

    "gear_transmission": make_profile(
        "Gear Transmission",
        "Gear transmission transfers rotational motion between mechanical components.",
        [
            "Driver gear",
            "Driven gear",
            "Gear teeth",
            "Rotational speed",
        ],
        "The driver gear rotates and engages the driven gear. "
        "The external gears rotate in opposite directions. "
        "The larger driven gear rotates more slowly than the driver.",
        [
            "Driven RPM = Driver RPM * N1/N2",
            "Speed ratio = 12/24 = 0.5",
        ],
        [
            "Driver: 12 teeth",
            "Driven: 24 teeth",
            "Driver speed: 60 RPM",
            "Driven speed: 30 RPM",
        ],
        [
            "Gears transfer rotation",
            "Tooth counts determine speed ratio",
            "External gears rotate in opposite directions",
        ],
    ),
}


CHEMICAL_PROFILES = {

    "sodium_chloride": (
        "Sodium Chloride",
        "NaCl",
        ["Sodium atom", "Chlorine atom", "Valence electrons"],
        "Sodium transfers one valence electron to chlorine. "
        "Sodium becomes a positive ion and chlorine becomes "
        "a negative ion. Electrostatic attraction produces ionic bonding.",
        ["Na loses one electron", "Cl gains one electron"],
        ["Na+ and Cl-", "Electron transfer: 1", "Net charge: 0"],
    ),

    "magnesium_oxide": (
        "Magnesium Oxide",
        "MgO",
        ["Magnesium atom", "Oxygen atom", "Valence electrons"],
        "Magnesium transfers two valence electrons to oxygen. "
        "The resulting magnesium and oxide ions carry opposite "
        "charges and attract through ionic bonding.",
        ["Mg loses two electrons", "O gains two electrons"],
        ["Mg2+ and O2-", "Electron transfer: 2", "Net charge: 0"],
    ),

    "hydrogen": (
        "Hydrogen Covalent Bonding",
        "H2",
        ["Two hydrogen atoms", "Two valence electrons"],
        "Two hydrogen atoms share a pair of electrons. "
        "The shared pair forms a single covalent bond "
        "between the atoms.",
        ["One shared electron pair", "Single covalent bond"],
        ["H-H", "Shared electrons: 2"],
    ),

    "oxygen": (
        "Oxygen Covalent Bonding",
        "O2",
        ["Two oxygen atoms", "Six valence electrons per atom"],
        "The oxygen atoms share two electron pairs "
        "to form a double covalent bond. Other valence "
        "electrons remain as nonbonding pairs in this simplified model.",
        ["Two shared electron pairs", "Double covalent bond"],
        ["O=O", "Shared electrons: 4"],
    ),

    "nitrogen": (
        "Nitrogen Covalent Bonding",
        "N2",
        ["Two nitrogen atoms", "Five valence electrons per atom"],
        "The nitrogen atoms share three electron pairs. "
        "These shared electrons form a triple covalent bond "
        "between the two nitrogen atoms.",
        ["Three shared electron pairs", "Triple covalent bond"],
        ["Triple bond", "Shared electrons: 6"],
    ),
}


def get_chemical_profile(model):

    title, formula, parts, mechanism, rules, example = (
        CHEMICAL_PROFILES[model]
    )

    return make_profile(
        title,
        f"This example explains chemical bonding in {title}.",
        parts,
        mechanism,
        [f"Formula: {formula}", *rules],
        example,
        [
            f"Chemical formula: {formula}",
            *rules,
            "Simplified valence electron model",
        ],
    )


ELEMENT_NAMES = {
    "H": "hydrogen",
    "O": "oxygen",
    "N": "nitrogen",
    "C": "carbon",
    "Cl": "chlorine",
}


def get_molecular_profile(model):

    if model == "methane":

        definition = {
            "name": "Methane",
            "formula": "CH4",
            "geometry": "tetrahedral",
            "bond_angle_degrees": 109.47,
            "composition": {"C": 1, "H": 4},
            "bonds": [{"order": 1}] * 4,
        }

    else:

        definition = get_molecule_definition(model)

        validate_molecule_definition(definition)

    formula = definition["formula"]
    name = definition["name"]
    geometry = definition["geometry"]

    composition = definition["composition"]

    parts = [
        f"{count} {ELEMENT_NAMES[symbol]} atom"
        + ("s" if count > 1 else "")
        for symbol, count in composition.items()
    ]

    bond_counts = Counter(
        bond["order"]
        for bond in definition["bonds"]
    )

    bond_names = {
        1: "single",
        2: "double",
        3: "triple",
    }

    bonds = [
        f"{count} {bond_names[order]} covalent bond"
        + ("s" if count > 1 else "")
        for order, count in sorted(bond_counts.items())
    ]

    angle = definition.get("bond_angle_degrees")

    rules = [
        f"Formula: {formula}",
        f"Geometry: {geometry}",
        *bonds,
    ]

    if angle is not None:

        rules.append(
            f"Bond angle: {angle} degrees"
        )

    example = [
        f"Total atoms: {sum(composition.values())}",
        f"Total bonds: {len(definition['bonds'])}",
        *parts,
    ]

    return make_profile(
        f"{name} Molecular Structure",
        f"The molecular structure of {name} is represented "
        f"by the formula {formula}.",
        parts,
        "The animation first displays the individual atoms, "
        "then arranges them and reveals their chemical bonds. "
        f"The resulting schematic structure has {geometry} geometry.",
        rules,
        example,
        rules,
    )


def get_specialized_profile(engine, model):

    if engine == "physics":

        profile = PHYSICS_PROFILES[model]

    elif engine == "machine_learning":

        profile = ML_PROFILES[model]

    elif engine == "engineering":

        profile = ENGINEERING_PROFILES[model]

    elif engine == "chemical_interaction":

        profile = get_chemical_profile(model)

    elif engine == "molecular_structure":

        profile = get_molecular_profile(model)

    elif engine == "stem_3d":

        if model in ("water", "methane"):

            profile = get_molecular_profile(model)

        elif model == "gradient_descent":

            profile = ML_PROFILES[model]

        elif model == "projectile":

            profile = PHYSICS_PROFILES[
                "projectile_motion"
            ]

        else:

            raise ValueError(
                f"Unsupported 3D model: {model}"
            )

    else:

        raise ValueError(
            f"Unsupported engine: {engine}"
        )

    return deepcopy(profile)

BIOLOGY_PROFILES = {

    "dna_replication": make_profile(
        "DNA Replication",

        "DNA replication produces copies of DNA "
        "before cell division.",

        [
            "Two original DNA strands",
            "Complementary nucleotides",
            "Adenine and thymine",
            "Cytosine and guanine",
        ],

        "The two original DNA strands separate. "
        "Each original strand acts as a template. "
        "Complementary nucleotides form new strands. "
        "Two double-stranded DNA molecules are produced.",

        [
            "A pairs with T",
            "C pairs with G",
            "Semi-conservative replication",
        ],

        [
            "Original strand: ATCGAT",
            "Complementary strand: TAGCTA",
            "Two daughter DNA molecules",
            "One original and one new strand per molecule",
        ],

        [
            "Original DNA strands separate",
            "Complementary base pairing forms new strands",
            "Each daughter molecule retains one original strand",
        ],
    ),
}


def get_scientific_profile(engine, model):

    if engine == "biology":

        return deepcopy(
            BIOLOGY_PROFILES[model]
        )

    return get_specialized_profile(
        engine,
        model,
    )
