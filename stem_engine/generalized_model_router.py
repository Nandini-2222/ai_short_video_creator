
import re
from .generalized_computation import (
    proportional_transfer,
    planar_chain,
    beam_reactions,
    pressure_difference,
    flux_rate,
    osmotic_pressure
)

MODELS = {
    "transformer": {
        "primitive": "proportional_transfer",
        "aliases": [
            "electrical transformer working principle",
            "electrical transformer",
            "working of a transformer",
            "step up transformer",
            "step down transformer"
        ]
    },
    "hydraulics": {
        "primitive": "proportional_transfer",
        "aliases": [
            "hydraulic braking system",
            "hydraulic press",
            "hydraulic force multiplication",
            "pascal law"
        ]
    },
    "kinematics": {
        "primitive": "articulated_chain",
        "aliases": [
            "robotic arm kinematics",
            "forward kinematics",
            "planar robotic arm",
            "two link robotic arm"
        ]
    },
    "beam": {
        "primitive": "force_equilibrium",
        "aliases": [
            "load distribution in bridges",
            "simply supported beam",
            "beam reactions",
            "bridge load distribution"
        ]
    },
    "bernoulli": {
        "primitive": "pressure_flow",
        "aliases": [
            "bernoulli principle",
            "bernoullis principle",
            "bernoullis principle in aircraft lift",
            "bernoulli principle in aircraft lift"
        ]
    },
    "induction": {
        "primitive": "field_change",
        "aliases": [
            "electromagnetic induction",
            "faraday law",
            "faradays law",
            "faradays law of induction"
        ]
    },
    "osmosis": {
        "primitive": "membrane_transport",
        "aliases": [
            "osmosis",
            "osmotic pressure",
            "osmosis in cells"
        ]
    }
}

def normalize(topic):
    text = str(topic).lower()
    text = text.replace("'", "").replace(chr(8217), "")
    text = re.sub(r"[^a-z0-9 ]", " ", text)
    text = " ".join(text.split())
    text = re.sub(
        r"^(explain|describe|demonstrate|what is|how does) ",
        "", text
    )
    text = re.sub(r"^(the) ", "", text)
    text = re.sub(r" (work|works|explained)$", "", text)
    return text.strip()

def resolve(topic):
    query = normalize(topic)

    for model, spec in MODELS.items():
        if query in spec["aliases"]:
            return {
                "supported": True,
                "model": model,
                "primitive": spec["primitive"],
                "normalized_topic": query,
                "additional_ai_calls": 0
            }

    return {
        "supported": False,
        "model": None,
        "primitive": None,
        "normalized_topic": query,
        "additional_ai_calls": 0
    }

def build_visual_data(topic):
    route = resolve(topic)

    if not route["supported"]:
        return None

    model = route["model"]

    if model == "transformer":
        primary, secondary = 100, 200
        voltage = 120

        if route["normalized_topic"] == "step down transformer":
            primary, secondary = 200, 100
            voltage = 240

        result = proportional_transfer(
            voltage, primary, secondary
        )

        data = {
            "primary_turns": primary,
            "secondary_turns": secondary,
            "input_voltage": voltage,
            "output_voltage": result["output"],
            "ratio": result["ratio"],
            "formula": "Vs/Vp = Ns/Np",
            "unit": "V",
            "assumption": "Ideal AC transformer"
        }

    elif model == "hydraulics":
        result = proportional_transfer(50, 2, 10)

        data = {
            "input_force": 50,
            "input_area_cm2": 2,
            "output_area_cm2": 10,
            "output_force": result["output"],
            "pressure_pa": 50 / 0.0002,
            "formula": "F2 = F1 * A2/A1",
            "assumption": "Ideal static hydraulic system"
        }

    elif model == "kinematics":
        lengths = [1, 1]
        frames = []

        for angle in range(0, 91, 15):
            result = planar_chain(lengths, [0, angle])

            frames.append({
                "angles": [0, angle],
                "positions": result["joint_positions"],
                "end_effector": result["end_effector"]
            })

        data = {
            "link_lengths": lengths,
            "frames": frames,
            "unit": "m",
            "angle_convention": "relative_joint_degrees",
            "assumption": "Rigid planar links"
        }

    elif model == "beam":
        frames = []

        for position in range(1, 10):
            result = beam_reactions(
                10, [(position, 100)]
            )

            frames.append({
                "load_position": position,
                "load_force": 100,
                **result
            })

        data = {
            "span": 10,
            "frames": frames,
            "force_unit": "N",
            "length_unit": "m",
            "assumption": "Simply supported beam with point load"
        }

    elif model == "bernoulli":
        data = {
            "density": 1.2,
            "velocity_a": 10,
            "velocity_b": 20,
            "pressure_a_minus_b": pressure_difference(
                1.2, 10, 20
            ),
            "pressure_unit": "Pa",
            "formula": "P + 0.5*rho*v^2 = constant",
            "assumption": "Steady incompressible inviscid flow at equal height along a streamline",
            "limitation": "Pressure difference alone does not predict total aircraft lift"
        }

    elif model == "induction":
        result = flux_rate(100, 0.01, 0.03, 0.5)

        data = {
            "turns": 100,
            "initial_flux": 0.01,
            "final_flux": 0.03,
            "duration": 0.5,
            **result,
            "formula": "EMF = -N*dPhi/dt",
            "assumption": "Uniform flux linkage and constant flux change rate"
        }

    elif model == "osmosis":
        frames = []

        for concentration in [0, 0.25, 0.5, 0.75, 1]:
            frames.append({
                "concentration_mol_m3": concentration,
                "osmotic_pressure_pa": osmotic_pressure(
                    concentration, 300
                )
            })

        data = {
            "temperature_kelvin": 300,
            "frames": frames,
            "formula": "Pi = i*c*R*T",
            "van_t_hoff_factor": 1,
            "assumption": "Ideal dilute solution",
            "limitation": "Osmotic pressure is not a membrane transport rate"
        }

    else:
        raise ValueError("Unsupported model")

    return {
        **route,
        "visual_data": data,
        "data_source": "deterministic_python_computation",
        "illustrative_example": True,
        "additional_ai_calls": 0
    }



# NATURAL_LANGUAGE_MODEL_ROUTING_V2

def normalize(topic):

    text = str(topic).casefold()

    text = re.sub(
        r"['?]", "", text
    )

    text = re.sub(
        r"[^a-z0-9 ]", " ", text
    )

    text = " ".join(text.split())

    prefixes = (
        r"^(?:please|explain|describe|"
        r"demonstrate|illustrate|"
        r"what is|what are|how does|"
        r"how do|how|the process of|"
        r"the working principle of|"
        r"working principle of|"
        r"working of|process of|"
        r"principle of|the|a|an)\s+"
    )

    while True:

        updated = re.sub(
            prefixes, "", text
        ).strip()

        if updated == text:
            break

        text = updated

    text = re.sub(
        r"\s+(?:work|works|working|"
        r"explained|working principle)$",
        "",
        text
    )

    return text.strip()


# Extend existing model vocabulary.

EXTRA_ALIASES = {

    "hydraulics": [
        "hydraulics",
        "hydraulic lift",
        "hydraulic lifts",
        "hydraulic jack",
        "pascals law",
        "pascal principle",
        "pascals principle"
    ],

    "transformer": [
        "transformer",
        "transformers",
        "electric transformer"
    ],

    "kinematics": [
        "robotic arm",
        "robot arm kinematics",
        "planar arm kinematics"
    ],

    "beam": [
        "beam equilibrium",
        "beam support reactions"
    ],

    "bernoulli": [
        "bernoulli equation",
        "bernoullis equation",
        "bernoulli law"
    ],

    "induction": [
        "electromagnetic induction",
        "faradays law of electromagnetic induction"
    ],

    "osmosis": [
        "osmosis process",
        "osmotic transport"
    ]
}

for model, aliases in EXTRA_ALIASES.items():

    MODELS[model]["aliases"] = list(
        dict.fromkeys(
            MODELS[model]["aliases"] + aliases
        )
    )


def resolve(topic):

    query = normalize(topic)

    matches = []

    for model, spec in MODELS.items():

        aliases = {
            normalize(alias)
            for alias in spec["aliases"]
        }

        if query in aliases:

            matches.append(model)

    # Avoid guessing when a topic is ambiguous.

    if len(matches) != 1:

        return {
            "supported": False,
            "model": None,
            "primitive": None,
            "normalized_topic": query,
            "additional_ai_calls": 0
        }

    model = matches[0]

    return {
        "supported": True,
        "model": model,
        "primitive": MODELS[model]["primitive"],
        "normalized_topic": query,
        "additional_ai_calls": 0
    }

