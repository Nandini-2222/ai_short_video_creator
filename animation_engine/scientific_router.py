import re

from animation_engine.dimension_router import (
    select_dimension_route,
)

from animation_engine.animation_router import (
    normalize_topic,
)


SCIENTIFIC_CAPABILITIES = {

    "dna_replication": {

        "aliases": [
            "dna replication",
            "dna duplication",
            "semiconservative replication",
            "semi conservative replication",
        ],

        "engine": "biology",

        "model": "dna_replication",

        "dimension": "2d",

        "minimum_duration": 6,

    },

}


MECHANISM_ROLES = {
    "mechanism",
    "visual_demonstration",
    "worked_example",
}


def select_scientific_route(
    topic,
    scene_role="mechanism",
    scene_title="",
    level="beginner",
    dimension="auto",
):

    normalized = normalize_topic(topic)

    base_route = select_dimension_route(
        topic,
        dimension,
    )

    result = {
        **base_route,
        "scene_role": scene_role,
        "scene_title": scene_title,
        "scientific_animation": False,
        "additional_ai_calls": 0,
    }

    # Do not substitute an unrelated ANN or circuit demonstration.
    from stem_engine.engineering_profiles import lookup
    if lookup(topic) or re.search(r"\b(cnn|rnn|lstm|convolutional|recurrent|backpropagation|transformer)\b", normalized):
        result.update(route_type="generalized_2d", selected_dimension="2d", engine="existing_hybrid_pipeline", model=None, scientific_animation=False, reason="Topic-specific content; specialized renderer not registered")
        return result

    # Keep introduction and summary scenes
    # in the generalized educational renderer.

    if scene_role not in MECHANISM_ROLES:

        result.update({
            "route_type": "generalized_2d",
            "selected_dimension": "2d",
            "engine": "existing_hybrid_pipeline",
            "model": None,
            "reason": "Supporting educational scene",
        })

        return result

    # Avoid replacing advanced explanations
    # or comparisons with basic demonstrations.

    from stem_engine.advanced_profiles import supports
    if (level not in {"beginner", "intermediate"} and not (level == "advanced" and supports(topic))) or re.search(
        r"\b(compare|comparison|versus|vs|advanced)\b",
        normalized,
    ):

        result.update({
            "route_type": "generalized_2d",
            "selected_dimension": "2d",
            "engine": "existing_hybrid_pipeline",
            "model": None,
            "reason": "Detailed explanation required",
        })

        return result

    # Check additional scientific capabilities.

    for definition in SCIENTIFIC_CAPABILITIES.values():

        matched = any(
            re.search(
                r"\b" + re.escape(alias) + r"\b",
                normalized,
            )
            for alias in definition["aliases"]
        )

        if matched:

            result.update({
                "route_type": "scientific_2d",
                "engine": definition["engine"],
                "model": definition["model"],
                "selected_dimension": "2d",
                "scientific_animation": True,
                "minimum_duration":
                    definition["minimum_duration"],
                "fallback_used": dimension == "3d",
                "reason":
                    "Reusable scientific animation matched",
            })

            return result

    # Reuse our existing specialized engines.

    if result["route_type"] in (
        "specialized_2d",
        "specialized_3d",
    ):

        result["scientific_animation"] = True

    return result


def build_scientific_scene_routes(package):

    routes = []

    scientific_count = 0

    for scene in package["scenes"]:

        route = select_scientific_route(
            topic=package["topic"],
            scene_role=scene["role"],
            scene_title=(
        scene.get("title")
            or scene.get("scene_title")
            or scene.get("purpose")
            or ""
        ),
            level=package.get("level", "beginner"),
            dimension=package.get(
                "requested_dimension",
                "auto",
            ),
        )

        # Avoid repeating the complete specialized
        # demonstration in multiple scenes.

        if route["scientific_animation"]:

            if scientific_count >= 1:

                route.update({
                    "scientific_animation": False,
                    "route_type": "generalized_2d",
                    "selected_dimension": "2d",
                    "engine": "existing_hybrid_pipeline",
                    "model": None,
                    "reason":
                        "Avoid repeated scientific demonstration",
                })

            else:

                scientific_count += 1

        routes.append({
            "scene_number": scene["scene_number"],
            **route,
        })

    return {
        "status": "scientific_routes_ready",
        "topic": package["topic"],
        "scene_count": len(routes),
        "scientific_scene_count": scientific_count,
        "routes": routes,
        "additional_ai_calls": 0,
    }
# PHASE8E4: conservative routing boundary for unfamiliar topics.
_original_scientific_route = select_scientific_route

def select_scientific_route(topic, scene_role="mechanism", scene_title="", level="beginner", dimension="auto"):
    from stem_engine.topic_normalization import concept_query
    from stem_engine.engineering_profiles import lookup
    from animation_engine.animation_router import ANIMATION_ROUTES
    from animation_engine.dimension_router import THREE_D_CAPABILITIES
    route = _original_scientific_route(topic, scene_role, scene_title, level, dimension)
    query = concept_query(topic)
    query = re.sub(r"^(?:2d|3d) ", "", query)
    aliases = {concept_query(a) for d in ANIMATION_ROUTES.values() for group in d['models'].values() for a in group}
    aliases.update(concept_query(a) for d in THREE_D_CAPABILITIES.values() for a in d['aliases'])
    aliases.update(concept_query(a) for d in SCIENTIFIC_CAPABILITIES.values() for a in d['aliases'])
    aliases.update({'molecular structure of water','ionic bonding in sodium chloride','electrical circuit and ohm s law'})
    if lookup(topic):
        route['coverage_mode'] = 'registered_profile'
    elif query in aliases:
        route['coverage_mode'] = 'registered_scientific_concept'
    else:
        route.update(route_type='generalized_2d', selected_dimension='2d', engine='existing_hybrid_pipeline', model=None, scientific_animation=False, fallback_used=dimension=='3d', reason='Unfamiliar or composite topic: use validated general educational scenes', coverage_mode='generalized_fallback')
        for key in ('module','function','minimum_duration'):
            route.pop(key,None)
    return route



# UNIFIED_CONCEPT_ROUTING_A13

_previous_a13_scientific_route = select_scientific_route


def select_scientific_route(
    topic,
    scene_role="mechanism",
    scene_title="",
    level="beginner",
    dimension="auto"
):

    from stem_engine.unified_concept_normalizer import (
        normalize_concept
    )

    from animation_engine.animation_router import (
        ANIMATION_ROUTES
    )

    original = _previous_a13_scientific_route(
        topic, scene_role, scene_title,
        level, dimension
    )

    if original.get("scientific_animation"):
        return original

    if level not in ("beginner", "intermediate"):
        return original

    if dimension == "3d":
        return original

    if scene_role not in MECHANISM_ROLES:
        return original

    query = normalize_concept(topic)

    registered = {
        normalize_concept(alias)
        for definition in ANIMATION_ROUTES.values()
        for aliases in definition["models"].values()
        for alias in aliases
    }

    registered.update(
        normalize_concept(alias)
        for definition in SCIENTIFIC_CAPABILITIES.values()
        for alias in definition["aliases"]
    )

    if query not in registered:
        return original

    candidate = _previous_a13_scientific_route(
        query, scene_role, scene_title,
        level, dimension
    )

    if not candidate.get("scientific_animation"):
        return original

    candidate["topic"] = topic

    candidate["normalized_concept"] = query

    candidate["routing_source"] = (
        "unified_concept_normalization"
    )

    return candidate
