import streamlit as st

from agents.research_agent import research_topic, get_research_metrics

from database.session import (
    save_topic,
    save_research,
    get_topic,
    get_research,
)

from stem_engine.educational_workflow import (
    set_workflow_topic,
    get_workflow,
    educational_mode,
    save_workflow_stage,
)

# ==========================================================
# RESEARCH PAGE
# ==========================================================

def show_research():

    st.title("🔬 AI Research Agent")

    st.caption(
        "Generate detailed research reports powered by "
        "AI + Live Web Search"
    )

    # ======================================================
    # LOAD SELECTED TOPIC
    # ======================================================

    saved_topic = get_topic()
    workflow = get_workflow(st.session_state)
    if educational_mode(st.session_state) and workflow.get("topic"):
        saved_topic = workflow["topic"]
        saved = workflow.get("research") or {}
        st.session_state["research_report"] = saved.get("report", "")
        st.session_state["research_topic"] = saved_topic
        st.session_state["research_metrics"] = saved.get("metrics", {})
    elif st.session_state.pop("restore_original_research", False):
        st.session_state["research_report"] = get_research() or ""
        st.session_state["research_topic"] = saved_topic or ""
        st.session_state.pop("research_metrics", None)

    topic = st.text_input(
        "Enter Topic",
        value=saved_topic or "",
        placeholder=(
            "Example: AI Teachers, Tesla Robot, GTA 6..."
        ),
    )

    if saved_topic:

        st.success(
            "Topic loaded from current workflow."
        )

    st.markdown("---")

    # ======================================================
    # GENERATE RESEARCH
    # ======================================================

    # PHASE17R2_REFRESH_WIDGET
    force_refresh = st.checkbox("Fetch fresh research (ignore saved cache)", value=False, key="research_force_refresh")

    if st.button(
        "🚀 Generate Research Report",
        use_container_width=True,
        type="primary",
    ):

        topic = topic.strip()

        if not topic:

            st.warning(
                "Please enter a topic."
            )

            return

        # --------------------------------------------------
        # SAVE TOPIC
        # --------------------------------------------------

        try:

            save_topic(topic)

        except Exception as e:

            st.warning(
                f"Could not save topic: {e}"
            )

        # --------------------------------------------------
        # RESEARCH
        # --------------------------------------------------

        with st.spinner(
            "🔎 Researching the latest information "
            "from the web..."
        ):

            try:

                report = research_topic(
                    topic, force_refresh=force_refresh
                )
                st.session_state["research_metrics"] = get_research_metrics()
                if force_refresh and st.session_state["research_metrics"].get("cache_hit"):
                    raise RuntimeError("Fresh research requested but cache was returned. Please retry.")

            except Exception as e:

                st.error(
                    "Unable to generate research."
                )

                st.exception(e)

                return

        # --------------------------------------------------
        # VALIDATE
        # --------------------------------------------------

        if not report:

            st.error(
                "No research report was generated."
            )

            return

        report = str(
            report
        ).strip()

        if not report:

            st.error(
                "The research report is empty."
            )

            return

        # --------------------------------------------------
        # SAVE RESEARCH
        # --------------------------------------------------

        try:

            save_research(
                report
            )

            st.success(
                "✅ Research completed and saved."
            )

        except Exception as e:

            st.warning(
                f"Research generated, but could not "
                f"be saved: {e}"
            )

        # --------------------------------------------------
        # SESSION STATE
        # --------------------------------------------------

        st.session_state[
            "research_report"
        ] = report

        st.session_state[
            "research_topic"
        ] = topic

                # Educational workflow integration
        set_workflow_topic(
            st.session_state,
            topic,
        )

        save_workflow_stage(
            st.session_state,
            "research",
            {
                "topic": topic,
                "report": report,
                "source": "research_agent",
                "metrics": st.session_state.get("research_metrics", {}),
            },
        )

    # ======================================================
    # LOAD REPORT
    # ======================================================

    report = st.session_state.get(
        "research_report",
        "",
    )

    if not report:

        st.info(
            "Enter a topic and click "
            "**Generate Research Report**."
        )

        return

    # ======================================================
    # REPORT TOPIC
    # ======================================================

    research_topic_name = (
        st.session_state.get(
            "research_topic",
            topic,
        )
    )

    # ======================================================
    # REPORT HEADER
    # ======================================================

    st.markdown("---")

    st.subheader(
        f"📚 Research: {research_topic_name}"
    )

    # ======================================================
    # REPORT ACTIONS
    # ======================================================

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🔄 Research Again",
            use_container_width=True,
        ):

            st.info("Enable Fetch fresh research above, then click Generate Research Report. Regenerating research may reset downstream stages.")

    with col2:

        safe_filename = (
            research_topic_name
            .replace(" ", "_")
            .replace("/", "_")
            .replace("\\", "_")
        )

        safe_filename = (
            safe_filename[:60]
            or "research"
        )

        st.download_button(
            "⬇️ Download Report",
            data=report,
            file_name=f"{safe_filename}_research.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown("---")

    # ======================================================
    # REPORT DISPLAY
    # ======================================================

    st.markdown(
        report
    )

    # ======================================================
    # REPORT END
    # ======================================================

    st.markdown("---")

    # ----------------------------------------------------------
    # RESEARCH STATUS
    # ----------------------------------------------------------
    # The Research Agent can fall back to the local model when
    # Tavily is unavailable. Show the correct status instead of
    # always claiming that live web sources were used.
    metrics = st.session_state.get("research_metrics", {})
    if metrics:
        st.caption(f"Source: {metrics.get('source')} | Time: {metrics.get('elapsed_seconds')}s | Web search attempts: {metrics.get('web_search_attempts')} | Local AI attempts: {metrics.get('local_ai_attempts')}")
    st.caption("Cached reports may be up to one hour old. Verify important claims against original sources. Local-only reports are not independently verified.")
