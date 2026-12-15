
"""
Connect scientific renderers with action timelines.
"""

from animation_engine.action_render_context import (
    ActionRenderContext,
)

from animation_engine.visual_objects.ml_renderer import (
    render_kmeans,
)


# Mapping for the existing two-iteration K-Means renderer.
# These are legacy boundary identifiers, not new timings.

KMEANS_BOUNDARIES = [

    ("initialize", 0.20),

    ("assign_1", 0.34625),

    ("update_1", 0.525),

    ("assign_2", 0.67125),

    ("update_2", 0.85),

    ("convergence", 0.94),
]


def render_action_kmeans(scene, timeline):

    context = ActionRenderContext(
        scene=scene,
        title="K-Means Clustering",
        timeline=timeline,
        legacy_boundaries=KMEANS_BOUNDARIES,
    )

    scientific_result = render_kmeans(context)

    if scientific_result["iteration_count"] != 2:
        raise ValueError("Unexpected iteration count.")

    if not scientific_result["converged"]:
        raise ValueError("K-Means did not converge.")

    sync_report = context.get_synchronization_report()

    result = {
        "status": "ml_render_completed",
        **scientific_result,
        "action_synchronization_report": sync_report,
        "additional_ai_calls": 0,
    }

    print("\n[ACTION SYNCHRONIZATION REPORT]")

    for key, value in sync_report.items():
        print(f"{key}: {value}")

    return result
