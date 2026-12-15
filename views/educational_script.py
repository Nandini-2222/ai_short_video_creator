"""Adaptive educational script interface (Batch 2)."""
import json
import time
import streamlit as st
from stem_engine.educational_workflow import get_workflow, save_workflow_stage, get_workflow_progress, educational_script_text


def render_educational_script():
    workflow = get_workflow(st.session_state)
    blueprint = workflow.get("story_plan")
    st.subheader("Educational Script Generator")
    if not blueprint:
        st.warning("Complete Story Planner first.")
        return
    st.info(workflow["topic"])
    st.write(f"{blueprint['level'].title()} | {blueprint['dimension'].upper()} | {blueprint['duration']} seconds | {blueprint['scene_count']} scenes")
    st.caption("Audience and explanation style guide AI fallback prompts; registered scientific profiles retain validated core explanations.")
    with st.expander("Research Information"):
        report = blueprint.get("research_report")
        st.text(report) if isinstance(report, str) else st.json(report) if report else st.caption("No research report available.")
    if st.button("Generate Educational Script", type="primary", key="generate_workflow_script"):
        try:
            from stem_engine.adaptive_pipeline import prepare_adaptive_content
            if not blueprint.get("adaptive_plan"):
                raise RuntimeError("Regenerate Story Planner to create the shared adaptive blueprint.")
            started = time.perf_counter()
            progress = st.progress(0.0)
            def notify(event):
                progress.progress(min(1.0, max(0.0, float(event.get("progress", 0))/0.45)), text=f"{event.get('stage', 'Preparing content')} | {time.perf_counter()-started:.1f}s elapsed")
            with st.spinner("Preparing validated educational content..."):
                context = prepare_adaptive_content(topic=workflow["topic"], level=blueprint["level"], dimension=blueprint["dimension"], target_duration=blueprint["duration"], scene_count=blueprint["scene_count"], research_report=blueprint.get("research_report"), progress_callback=notify, audience=blueprint.get("audience"), explanation_style=blueprint.get("explanation_style"), prepared_blueprint=blueprint)
            if context.get("status") != "content_prepared":
                raise RuntimeError("Content preparation did not complete.")
            save_workflow_stage(st.session_state, "script", {"adaptive_context": context})
            progress.progress(1.0, text=f"Completed in {time.perf_counter()-started:.1f}s")
        except Exception as exc:
            st.error(str(exc))
    script = educational_script_text(st.session_state)
    if not script:
        st.info("Generate the adaptive script to continue to SEO and Thumbnail.")
        return
    context = get_workflow(st.session_state)["script"]["adaptive_context"]
    package = context["content"]
    st.success("Adaptive educational script ready for SEO and Thumbnail Creator.")
    st.markdown(script)

    # PHASE16B1_RECOVERY_REPORT

    recovery = package.get("automatic_recovery_report") or {}

    if recovery:

        with st.expander(
            "Automatic Content Recovery",
            expanded=False,
        ):

            operations = recovery.get("operations", [])

            coverage = (
                package.get("summary_coverage_report")
                or recovery.get("summary_after")
                or {}
            )

            python_structures = sum(
                str(
                    scene.get("visual_structure_source") or ""
                ).startswith("python_")
                for scene in package.get("scenes", [])
            )

            a, b, c = st.columns(3)

            a.metric(
                "Recovery Operations",
                len(operations),
            )

            b.metric(
                "Python Visual Structures",
                python_structures,
            )

            c.metric(
                "Additional AI Calls",
                recovery.get("additional_ai_calls", 0),
            )

            if coverage.get("applicable"):

                ratio = float(
                    coverage.get("coverage_ratio", 0)
                )

                st.metric(
                    "Summary Concept Coverage",
                    f"{ratio * 100:.0f}%",
                )

                if coverage.get("requires_review"):

                    st.warning(
                        "Some assigned concepts are missing "
                        "from the summary."
                    )

                    st.write(
                        coverage.get("missing", [])
                    )

            if operations:

                st.dataframe(
                    operations,
                    use_container_width=True,
                )

            if recovery.get("blockers"):

                st.warning(
                    "Some recovery operations require review."
                )

                st.json(recovery["blockers"])

            st.caption(
                "Python-based recovery improves structural "
                "consistency without additional AI generation. "
                "Factual accuracy requires review."
            )

    with st.expander("Animation instructions and technical report"):
        st.json(package)
    st.download_button("Download Educational Script", script, "educational_script.txt")
    st.download_button("Download Scene Package", json.dumps(package, ensure_ascii=False, indent=2), "educational_scene_package.json")
    st.progress(get_workflow_progress(st.session_state)["progress"])
