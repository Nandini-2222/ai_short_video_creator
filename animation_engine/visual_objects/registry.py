
from copy import deepcopy
from importlib import import_module


VISUAL_OBJECT_REGISTRY = {

    "plant": {
        "name": "Plant",
        "category": "biology",
        "module": "animation_engine.visual_objects.biology",
        "factory": "create_plant",
        "keywords": [
            "plant",
            "plants",
            "leaf",
            "leaves",
            "roots",
            "stem",
            "photosynthesis",
            "vegetation",
        ],
        "supported_movements": [
            "highlight",
            "scale",
            "fade_in",
            "fade_out",
            "move",
        ],
        "default_parameters": {
            "scale": 1.0,
        },
        "named_parts": [
            "soil",
            "roots",
            "stem",
            "leaves",
        ],
        "status": "implemented",
    },

    "sun": {
        "name": "Sun",
        "category": "general",
        "module": "animation_engine.visual_objects.biology",
        "factory": "create_sun",
        "keywords": [
            "sun",
            "sunlight",
            "solar",
            "light energy",
        ],
        "supported_movements": [
            "highlight",
            "scale",
            "fade_in",
            "fade_out",
            "move",
        ],
        "default_parameters": {
            "radius": 0.32,
        },
        "named_parts": [],
        "status": "implemented",
    },

    "water_droplet": {
        "name": "Water Droplet",
        "category": "general",
        "module": "animation_engine.visual_objects.biology",
        "factory": "create_water_droplet",
        "keywords": [
            "water",
            "water droplet",
            "rain",
            "precipitation",
            "water absorption",
        ],
        "supported_movements": [
            "move",
            "move_along_path",
            "highlight",
            "scale",
            "fade_in",
            "fade_out",
        ],
        "default_parameters": {
            "scale": 1.0,
        },
        "named_parts": [],
        "status": "implemented",
    },

    "carbon_dioxide": {
        "name": "Carbon Dioxide",
        "category": "chemistry",
        "module": "animation_engine.visual_objects.biology",
        "factory": "create_gas_particle",
        "keywords": [
            "carbon dioxide",
            "co2",
            "co₂",
        ],
        "supported_movements": [
            "move",
            "move_along_path",
            "highlight",
            "fade_in",
            "fade_out",
        ],
        "default_parameters": {
            "label": "CO2",
            "color": "#FFFFFF",
            "radius": 0.28,
        },
        "named_parts": [],
        "status": "implemented",
    },

    "oxygen": {
        "name": "Oxygen",
        "category": "chemistry",
        "module": "animation_engine.visual_objects.biology",
        "factory": "create_gas_particle",
        "keywords": [
            "oxygen",
            "o2",
            "o₂",
        ],
        "supported_movements": [
            "move",
            "move_along_path",
            "highlight",
            "fade_in",
            "fade_out",
        ],
        "default_parameters": {
            "label": "O2",
            "color": "#60A5FA",
            "radius": 0.28,
        },
        "named_parts": [],
        "status": "implemented",
    },
}


# Register reusable Physics visual objects.

PHYSICS_OBJECT_DEFINITIONS = {

    "ball": {
        "name": "Ball",
        "factory": "create_ball",
        "keywords": [
            "ball",
            "falling object",
            "free fall",
            "projectile",
            "pendulum bob",
        ],
        "default_parameters": {
            "radius": 0.18,
            "color": "#60A5FA",
        },
        "named_parts": [],
    },

    "ground": {
        "name": "Ground",
        "factory": "create_ground",
        "keywords": [
            "ground",
            "ground surface",
            "landing",
            "free fall",
            "projectile motion",
        ],
        "default_parameters": {
            "width": 3.6,
            "height": 0.15,
            "color": "#64748B",
        },
        "named_parts": [
            "surface",
            "markings",
        ],
    },

    "force_arrow": {
        "name": "Force",
        "factory": "create_force_arrow",
        "keywords": [
            "force",
            "gravity",
            "gravitational acceleration",
            "free fall",
        ],
        "default_parameters": {
            "length": 0.65,
            "direction": "down",
            "label": "Force",
            "color": "#FACC15",
        },
        "named_parts": [
            "arrow",
            "label",
        ],
    },

    "spring": {
        "name": "Spring",
        "factory": "create_spring",
        "keywords": [
            "spring",
            "spring motion",
            "spring oscillation",
            "hooke s law",
        ],
        "default_parameters": {
            "length": 1.8,
            "width": 0.45,
            "coils": 8,
            "color": "#FFFFFF",
        },
        "named_parts": [],
    },

    "support": {
        "name": "Support",
        "factory": "create_support",
        "keywords": [
            "pendulum",
            "fixed support",
            "suspended spring",
        ],
        "default_parameters": {
            "width": 1.6,
            "height": 0.15,
            "color": "#64748B",
        },
        "named_parts": [
            "support",
            "pivot",
        ],
    },

}


for object_id, definition in (
    PHYSICS_OBJECT_DEFINITIONS.items()
):

    VISUAL_OBJECT_REGISTRY[object_id] = {
        **definition,
        "category": "physics",
        "module": (
            "animation_engine.visual_objects.physics"
        ),
        "supported_movements": [
            "move",
            "highlight",
            "fade_in",
            "fade_out",
        ],
        "status": "implemented",
    }


# ==========================================
# CHEMISTRY VISUAL OBJECT DEFINITIONS
# ==========================================

CHEMISTRY_OBJECT_DEFINITIONS = {

    "atom": {
        "name": "Atom",
        "factory": "create_atom",
        "keywords": [
            "atom",
            "atoms",
            "atomic structure",
            "chemical element",
            "chemical elements",
        ],
        "default_parameters": {
            "symbol": "C",
            "radius": 0.35,
        },
        "named_parts": [
            "body",
            "label",
        ],
    },

    "electron": {
        "name": "Electron",
        "factory": "create_electron",
        "keywords": [
            "electron",
            "electrons",
            "electron transfer",
            "shared electrons",
            "valence electrons",
        ],
        "default_parameters": {
            "radius": 0.12,
            "color": "#60A5FA",
            "show_charge": True,
        },
        "named_parts": [],
    },

    "proton": {
        "name": "Proton",
        "factory": "create_proton",
        "keywords": [
            "proton",
            "protons",
            "atomic nucleus",
        ],
        "default_parameters": {
            "radius": 0.18,
            "color": "#EF4444",
        },
        "named_parts": [],
    },

    "neutron": {
        "name": "Neutron",
        "factory": "create_neutron",
        "keywords": [
            "neutron",
            "neutrons",
            "atomic nucleus",
        ],
        "default_parameters": {
            "radius": 0.18,
            "color": "#94A3B8",
        },
        "named_parts": [],
    },

    "chemical_bond": {
        "name": "Chemical Bond",
        "factory": "create_chemical_bond",
        "keywords": [
            "chemical bond",
            "chemical bonds",
            "covalent bond",
            "covalent bonding",
            "single bond",
            "double bond",
            "triple bond",
        ],
        "default_parameters": {
            "length": 0.8,
            "bond_order": 1,
            "color": "#94A3B8",
        },
        "named_parts": [],
    },

    "electron_shell": {
        "name": "Electron Shell",
        "factory": "create_electron_shell",
        "keywords": [
            "electron shell",
            "electron shells",
            "electron configuration",
            "energy levels",
        ],
        "default_parameters": {
            "radius": 0.85,
            "electron_count": 2,
            "color": "#94A3B8",
        },
        "named_parts": [
            "shell",
            "electrons",
        ],
    },

}


for object_id, definition in (
    CHEMISTRY_OBJECT_DEFINITIONS.items()
):

    VISUAL_OBJECT_REGISTRY[object_id] = {
        **definition,
        "category": "chemistry",
        "module": (
            "animation_engine.visual_objects.chemistry"
        ),
        "supported_movements": [
            "move",
            "highlight",
            "fade_in",
            "fade_out",
        ],
        "status": "implemented",
    }


def get_available_objects(category=None):
    """Return implemented visual object definitions."""

    result = {}

    for object_id, definition in (
        VISUAL_OBJECT_REGISTRY.items()
    ):

        if definition["status"] != "implemented":
            continue

        if (
            category is not None
            and definition["category"] != category
        ):
            continue

        result[object_id] = deepcopy(definition)

    return result


def get_object_definition(object_id):
    """Return a registered object definition."""

    if object_id not in VISUAL_OBJECT_REGISTRY:

        raise ValueError(
            f"Unknown visual object: {object_id}"
        )

    return deepcopy(
        VISUAL_OBJECT_REGISTRY[object_id]
    )


def create_visual_object(
    object_id,
    parameters=None,
):
    """Create a Manim object using its registered factory."""

    definition = get_object_definition(
        object_id
    )

    if definition["status"] != "implemented":

        raise ValueError(
            f"Object is not implemented: {object_id}"
        )

    settings = deepcopy(
        definition["default_parameters"]
    )

    if parameters is not None:

        if not isinstance(parameters, dict):

            raise TypeError(
                "Parameters must be a dictionary."
            )

        unknown = (
            set(parameters) - set(settings)
        )

        if unknown:

            raise ValueError(
                f"Unsupported parameters: {unknown}"
            )

        settings.update(parameters)

    module = import_module(
        definition["module"]
    )

    factory = getattr(
        module,
        definition["factory"],
    )

    result = factory(**settings)

    if isinstance(result, dict):

        group = result["group"]

        parts = {
            key: value
            for key, value in result.items()
            if key != "group"
        }

    else:

        group = result
        parts = {}

    return {
        "object_id": object_id,
        "name": definition["name"],
        "category": definition["category"],
        "group": group,
        "parts": parts,
        "supported_movements": definition[
            "supported_movements"
        ],
    }

# Reusable DNA visual objects.

DNA_OBJECT_DEFINITIONS = {

    "nucleotide": {
        "name": "Nucleotide",
        "factory": "create_nucleotide",
        "keywords": [
            "nucleotide",
            "nucleotides",
            "nitrogenous base",
        ],
        "default_parameters": {
            "base": "A",
            "radius": 0.14,
        },
        "named_parts": [
            "body",
            "label",
        ],
    },

    "dna_strand": {
        "name": "DNA Strand",
        "factory": "create_dna_strand",
        "keywords": [
            "dna strand",
            "dna strands",
            "template strand",
        ],
        "default_parameters": {
            "sequence": "ATCGAT",
            "side": "left",
            "spacing": 0.38,
        },
        "named_parts": [
            "backbone",
            "bases",
        ],
    },

    "dna_ladder": {
        "name": "DNA Base Pairing",
        "factory": "create_dna_ladder",
        "keywords": [
            "base pairing",
            "complementary bases",
            "dna replication",
        ],
        "default_parameters": {
            "sequence": "ATCGAT",
            "spacing": 0.38,
        },
        "named_parts": [
            "left_strand",
            "right_strand",
            "left_bases",
            "right_bases",
            "bonds",
        ],
    },

    "dna_helix": {
        "name": "DNA Double Helix",
        "factory": "create_dna_helix",
        "keywords": [
            "dna",
            "double helix",
            "dna structure",
        ],
        "default_parameters": {
            "sequence": "ATCGATCG",
            "height": 2.8,
            "radius": 0.65,
        },
        "named_parts": [
            "left_strand",
            "right_strand",
            "bonds",
            "bases",
        ],
    },
}


for object_id, definition in DNA_OBJECT_DEFINITIONS.items():

    VISUAL_OBJECT_REGISTRY[object_id] = {
        **definition,
        "category": "biology",
        "module": (
            "animation_engine.visual_objects.dna"
        ),
        "supported_movements": [
            "move",
            "highlight",
            "fade_in",
            "fade_out",
        ],
        "status": "implemented",
    }