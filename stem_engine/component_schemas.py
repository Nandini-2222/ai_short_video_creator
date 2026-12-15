
"""
Component-Specific JSON Schema Engine.

Responsible for:
- Creating structured output schemas for Qwen
- Restricting generated educational data
- Defining allowed mathematical models
- Defining supported model parameters
- Validating component-specific responses

Numerical calculations remain under Python control.
"""

from copy import deepcopy

from .network_semantic_validator import (
    validate_network_semantics,
)

from .simulation_engine.mathematical_models import (
    GRAPH_MODELS,
    MOTION_MODELS,
)


# ==================================================
# 1. SUPPORTED COMPONENTS
# ==================================================

SUPPORTED_COMPONENTS = (
    "motion",
    "graph",
    "process",
    "network",
)


# ==================================================
# 2. REUSABLE SCHEMA BUILDERS
# ==================================================

def string_schema(
    min_length=1,
    max_length=180,
):

    return {
        "type": "string",
        "minLength": min_length,
        "maxLength": max_length,
    }


def number_schema(minimum, maximum):

    return {
        "type": "number",
        "minimum": minimum,
        "maximum": maximum,
    }


def integer_schema(minimum, maximum):

    return {
        "type": "integer",
        "minimum": minimum,
        "maximum": maximum,
    }


def array_schema(
    items,
    minimum,
    maximum,
):

    return {
        "type": "array",
        "items": items,
        "minItems": minimum,
        "maxItems": maximum,
    }


def object_schema(
    properties,
    required=None,
):

    return {
        "type": "object",
        "properties": properties,
        "required": (
            list(properties.keys())
            if required is None
            else list(required)
        ),
        "additionalProperties": False,
    }


# ==================================================
# 3. MATHEMATICAL MODEL PARAMETER SCHEMAS
# ==================================================

GRAPH_PARAMETER_SCHEMAS = {

    "linear": {

        "a": number_schema(-10, 10),

        "b": number_schema(-10, 10),

        "x_min": number_schema(-20, 20),

        "x_max": number_schema(-20, 20),

    },

    "quadratic": {

        "a": number_schema(-10, 10),

        "b": number_schema(-10, 10),

        "c": number_schema(-10, 10),

        "x_min": number_schema(-20, 20),

        "x_max": number_schema(-20, 20),

    },

    "sine": {

        "amplitude": number_schema(0.1, 10),

        "frequency": number_schema(0.1, 5),

        "phase": number_schema(-6.28, 6.28),

        "x_min": number_schema(-20, 20),

        "x_max": number_schema(-20, 20),

    },

    "cosine": {

        "amplitude": number_schema(0.1, 10),

        "frequency": number_schema(0.1, 5),

        "phase": number_schema(-6.28, 6.28),

        "x_min": number_schema(-20, 20),

        "x_max": number_schema(-20, 20),

    },

    "exponential": {

        "a": number_schema(-10, 10),

        "rate": number_schema(-2, 2),

        "x_min": number_schema(-20, 20),

        "x_max": number_schema(-20, 20),

    },

}


MOTION_PARAMETER_SCHEMAS = {

    "free_fall": {

        "height": number_schema(0.1, 100),

        "gravity": number_schema(0.1, 30),

    },

    "projectile": {

        "speed": number_schema(0.1, 100),

        "angle_degrees": number_schema(1, 89),

        "gravity": number_schema(0.1, 30),

    },

    "circular": {

        "radius": number_schema(0.1, 10),

        "angular_speed": number_schema(0.1, 5),

        "duration": number_schema(0.5, 20),

    },

    "pendulum": {

        "length": number_schema(0.1, 10),

        "angle_degrees": number_schema(1, 15),

        "gravity": number_schema(0.1, 30),

        "duration": number_schema(0.5, 20),

    },

}


# ==================================================
# 4. LEARNING TAKEAWAYS SCHEMA
# ==================================================

def build_takeaways_schema():

    return array_schema(

        items=string_schema(1, 180),

        minimum=2,

        maximum=4,

    )


# ==================================================
# 5. MODEL SELECTION SCHEMA
# ==================================================

def build_model_selection_schema(
    component_type,
):

    if component_type == "graph":

        models = list(GRAPH_MODELS)

    elif component_type == "motion":

        models = list(MOTION_MODELS)

    else:

        raise ValueError(
            "Model selection is supported only "
            "for graph and motion components."
        )

    return object_schema({

        "model": {

            "type": "string",

            "enum": models + ["unsupported"],

        },

    })


# ==================================================
# 6. GRAPH CONTENT SCHEMA
# ==================================================

def build_graph_schema(model):

    if model not in GRAPH_PARAMETER_SCHEMAS:

        raise ValueError(
            f"Unsupported graph model: {model}"
        )

    parameters = deepcopy(
        GRAPH_PARAMETER_SCHEMAS[model]
    )

    return object_schema({

        "model": {

            "type": "string",

            "enum": [model],

        },

        "parameters": object_schema(
            parameters
        ),

        "title": string_schema(1, 100),

        "x_label": string_schema(1, 40),

        "y_label": string_schema(1, 40),

        "learning_takeaways": (
            build_takeaways_schema()
        ),

    })


# ==================================================
# 7. MOTION CONTENT SCHEMA
# ==================================================

def build_motion_schema(model):

    if model not in MOTION_PARAMETER_SCHEMAS:

        raise ValueError(
            f"Unsupported motion model: {model}"
        )

    parameters = deepcopy(
        MOTION_PARAMETER_SCHEMAS[model]
    )

    return object_schema({

        "model": {

            "type": "string",

            "enum": [model],

        },

        "parameters": object_schema(
            parameters
        ),

        "object_type": {

            "type": "string",

            "enum": [
                "dot",
                "circle",
                "square",
                "triangle",
            ],

        },

        "learning_takeaways": (
            build_takeaways_schema()
        ),

    })


# ==================================================
# 8. PROCESS CONTENT SCHEMA
# ==================================================

def build_process_schema():

    stage_schema = object_schema({

        "label": string_schema(1, 60),

        "description": string_schema(1, 180),

    })

    return object_schema({

        "title": string_schema(1, 100),

        "stages": array_schema(

            items=stage_schema,

            minimum=2,

            maximum=6,

        ),

        "learning_takeaways": (
            build_takeaways_schema()
        ),

    })


# ==================================================
# 9. NETWORK CONTENT SCHEMA
# ==================================================

def build_network_schema():

    node_schema = object_schema({

        "id": string_schema(1, 20),

        "label": string_schema(1, 60),

        "layer": integer_schema(0, 5),

    })

    connection_schema = object_schema({

        "source": string_schema(1, 20),

        "target": string_schema(1, 20),

    })

    return object_schema({

        "title": string_schema(1, 100),

        "nodes": array_schema(

            items=node_schema,

            minimum=2,

            maximum=10,

        ),

        "connections": array_schema(

            items=connection_schema,

            minimum=1,

            maximum=20,

        ),

        "directed": {

            "type": "boolean",

        },

        "learning_takeaways": (
            build_takeaways_schema()
        ),

    })


# ==================================================
# 10. AUTOMATIC SCHEMA SELECTION
# ==================================================

def get_component_schema(
    component_type,
    model=None,
):

    if component_type == "graph":

        if model is None:

            return build_model_selection_schema(
                "graph"
            )

        return build_graph_schema(model)

    if component_type == "motion":

        if model is None:

            return build_model_selection_schema(
                "motion"
            )

        return build_motion_schema(model)

    if component_type == "process":

        return build_process_schema()

    if component_type == "network":

        return build_network_schema()

    raise ValueError(
        f"Unsupported component: {component_type}"
    )


# ==================================================
# 11. SCHEMA REGISTRY SUMMARY
# ==================================================

def get_schema_summary():

    return {

        "supported_components": list(
            SUPPORTED_COMPONENTS
        ),

        "graph_models": list(
            GRAPH_MODELS
        ),

        "motion_models": list(
            MOTION_MODELS
        ),

        "total_components": len(
            SUPPORTED_COMPONENTS
        ),

        "total_mathematical_models": (
            len(GRAPH_MODELS)
            + len(MOTION_MODELS)
        ),

        "numerical_data_source": (
            "python_calculation"
        ),

    }


# ==================================================
# 12. COMPONENT RESPONSE VALIDATION
# ==================================================


def validate_component_response(
    response,
    component_type,
    model=None,
    level="beginner",
):

    from jsonschema import Draft202012Validator

    schema = get_component_schema(
        component_type,
        model,
    )

    validator = Draft202012Validator(schema)

    errors = []
    semantic_validation = None

    # ==========================================
    # 1. Basic JSON schema validation
    # ==========================================

    for error in validator.iter_errors(response):

        errors.append({
            "field": ".".join(
                str(part)
                for part in error.absolute_path
            ),
            "message": error.message,
        })

    if errors:

        return {
            "status": "invalid",
            "valid": False,
            "component_type": component_type,
            "model": model,
            "errors": errors,
            "warnings": [],
            "semantic_validation": None,
        }

    # ==========================================
    # 2. Network relationship validation
    # ==========================================

    if component_type == "network":

        node_ids = [
            node["id"]
            for node in response["nodes"]
        ]

        if len(set(node_ids)) != len(node_ids):

            errors.append({
                "field": "nodes",
                "message": "Duplicate node IDs.",
            })

        known_ids = set(node_ids)

        seen_connections = set()

        for connection in response["connections"]:

            source = connection["source"]
            target = connection["target"]

            if (
                source not in known_ids
                or target not in known_ids
            ):

                errors.append({
                    "field": "connections",
                    "message": (
                        f"Unknown node in connection: "
                        f"{source} -> {target}"
                    ),
                })

            if source == target:

                errors.append({
                    "field": "connections",
                    "message": (
                        "Self-connections are not supported."
                    ),
                })

            edge = (source, target)

            if not response["directed"]:

                edge = tuple(sorted(edge))

            if edge in seen_connections:

                errors.append({
                    "field": "connections",
                    "message": "Duplicate connection.",
                })

            seen_connections.add(edge)

    # ==========================================
    # 3. Network semantic validation
    # ==========================================

    if component_type == "network" and not errors:

        semantic_validation = validate_network_semantics(
            response,
            level=level,
        )

        errors.extend(
            semantic_validation["errors"]
        )

    # ==========================================
    # 4. Graph and motion model validation
    # ==========================================

    if (
        component_type in ("graph", "motion")
        and model is not None
    ):

        from .simulation_engine.mathematical_models import (
            generate_graph_data,
            generate_motion_data,
        )

        try:

            if component_type == "graph":

                generate_graph_data(
                    model,
                    response["parameters"],
                )

            else:

                generate_motion_data(
                    model,
                    response["parameters"],
                )

        except (
            TypeError,
            ValueError,
            OverflowError,
        ) as error:

            errors.append({
                "field": "parameters",
                "message": str(error),
            })

    # ==========================================
    # 5. Final validation report
    # ==========================================

    return {

        "status": (
            "invalid" if errors else "valid"
        ),

        "valid": not errors,

        "component_type": component_type,

        "model": model,

        "errors": errors,

        "warnings": (
            semantic_validation["warnings"]
            if semantic_validation is not None
            else []
        ),

        "semantic_validation": semantic_validation,

    }
