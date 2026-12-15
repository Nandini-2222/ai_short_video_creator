"""
Educational production planner.

Reuses research output and prepares a structured
six-scene educational video blueprint.
"""

import streamlit as st

from stem_engine.educational_workflow import (
    get_workflow,
    update_workflow_settings,
    save_workflow_stage,
    get_workflow_progress,
)


SCENE_ROLES = [
    (
        "Introduction",
        "Introduce the topic and its importance.",
    ),
    (
        "Core Components",
        "Explain the main concepts and objects.",
    ),
    (
        "Working Mechanism",
        "Demonstrate how the concept works.",
    ),
    (
        "Conceptual or Mathematical Model",
        "Explain relevant relationships or classifications.",
    ),
    (
        "Worked Example or Application",
        "Demonstrate a practical example.",
    ),
    (
        "Summary",
        "Summarize the key learning outcomes.",
    ),
]


def render_educational_story_planner():

    st.subheader("Educational Production Planner")

    workflow = get_workflow(
        st.session_state
    )

    if not workflow.get("research"):

        st.warning(
            "Please complete Research first."
        )

        return

    topic = workflow["topic"]

    settings = workflow["settings"]

    st.info(f"Current topic: {topic}")

    st.caption(
        "Supports broad educational topics and "
        "specific scientific or engineering concepts."
    )

    with st.expander("Research Information"):

        st.write(
            workflow["research"]["report"]
        )

    col1, col2 = st.columns(2)

    with col1:

        levels = [
            "beginner",
            "intermediate",
            "advanced",
        ]

        level = st.selectbox(
            "Difficulty Level",
            levels,
            index=levels.index(
                settings["level"]
            ),
            format_func=str.title,
            key="workflow_edu_level",
        )

        audience = st.selectbox(
            "Target Audience",
            [
                "School Students",
                "College Students",
                "Engineering Students",
                "General Learners",
            ],
            index=1,
            key="workflow_edu_audience",
        )

    with col2:

        dimensions = ["auto", "2d", "3d"]

        dimension = st.selectbox(
            "Animation Dimension",
            dimensions,
            index=dimensions.index(
                settings["dimension"]
            ),
            format_func=lambda value: {
                "auto": "Automatic",
                "2d": "2D Animation",
                "3d": "3D Animation",
            }[value],
            key="workflow_edu_dimension",
        )

        explanation_style = st.selectbox(
            "Explanation Style",
            [
                "Automatic",
                "Concept Overview",
                "Detailed Concept Explanation",
            ],
            key="workflow_edu_style",
        )

    st.markdown("### Production Configuration")

    duration = st.selectbox("Target Duration (seconds)", [60, 75, 90], index=[60, 75, 90].index(settings.get("target_duration", 75)) if settings.get("target_duration", 75) in [60, 75, 90] else 1, key="workflow_edu_duration")

    a, b, c = st.columns(3)

    a.metric("Scenes", 6)
    b.metric("Target Duration", f"{duration} sec")
    c.metric("Format", "9:16")

    st.caption(
        "The final duration depends on narration. "
        "Unsupported 3D topics may use 2D animations."
    )

    if st.button(
        "Generate Educational Blueprint",
        type="primary",
        use_container_width=True,
        key="generate_edu_blueprint",
    ):

        try:

            update_workflow_settings(
                st.session_state,
                level=level,
                dimension=dimension,
                audience=audience,
                explanation_style=explanation_style,
                target_duration=duration,
                width=720,
                height=1280,
                fps=30,
            )

            blueprint = {
                "topic": topic,
                "content_type": "STEM Education",
                "audience": audience,
                "level": level,
                "dimension": dimension,
                "explanation_style": explanation_style,
                "duration": duration,
                "aspect_ratio": "9:16",
                "scene_count": 6,
                "research_report": workflow[
                    "research"
                ]["report"],
                "generation_method":
                    "structured_educational_planning",
                "additional_ai_calls": 0,
                "scenes": [],
            }

            from stem_engine.adaptive_topic_understanding import understand_adaptive_topic
            from stem_engine.adaptive_scene_planner import create_adaptive_scene_plan
            from stem_engine.knowledge_grounding import resolve_research
            with st.spinner("Preparing topic-specific educational blueprint..."):
                report, metadata = resolve_research(topic, level, blueprint["research_report"])
                topic_data = understand_adaptive_topic(topic, level=level, research_report=report)
                if topic_data.get("status") != "adaptive_topic_ready":
                    raise RuntimeError(str(topic_data.get("error") or topic_data.get("status")))
                plan = create_adaptive_scene_plan(topic_data, target_duration=duration, scene_count=6, research_report=report)
            blueprint.update(research_report=report, adaptive_topic_data=topic_data,
                             adaptive_plan=plan, scenes=plan["scenes"],
                             additional_ai_calls=topic_data.get("additional_ai_calls", 0),
                             generation_method=plan["generation_method"])
            if not plan.get("research_stage_planning") and not plan.get("research_concept_planning"):
                st.caption("Plan uses topic classification or a registered profile; complete research coverage is not verified.")

            save_workflow_stage(
                st.session_state,
                "story_plan",
                blueprint,
            )

            st.success(
                "Educational blueprint generated."
            )

        except Exception as exc:

            st.error(str(exc))

    workflow = get_workflow(
        st.session_state
    )

    blueprint = workflow.get(
        "story_plan"
    )

    if blueprint:

        st.markdown(
            "### Educational Scene Blueprint"
        )

        for scene in blueprint["scenes"]:

            with st.expander(
                f"Scene {scene['scene_number']} - "
                f"{scene['scene_title']}"
            ):

                st.write(scene["purpose"])

                st.caption(
                    "Estimated duration: "
                    f"{scene['estimated_duration']} seconds"
                )

        st.success(
            "Blueprint ready for Script Generator."
        )

        with st.expander("Technical Blueprint"):

            st.json(blueprint)

    progress = get_workflow_progress(
        st.session_state
    )

    st.progress(
        progress["progress"]
    )

    st.caption(
        f"Educational workflow: "
        f"{progress['progress']}% completed"
    )
