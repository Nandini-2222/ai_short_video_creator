import streamlit as st

from agents.research_agent import research_topic

from database.session import (
    save_topic,
    save_research,
    get_topic,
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

    topic = st.text_input(
        "Enter Topic",
        value=saved_topic or "",
        placeholder=(
            "Example: AI Teachers, Tesla Robot, GTA 6..."
        ),
    )

    if saved_topic:

        st.success(
            "✅ Topic imported from Trending."
        )

    st.markdown("---")

    # ======================================================
    # GENERATE RESEARCH
    # ======================================================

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
                    topic
                )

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

            st.session_state.pop(
                "research_report",
                None,
            )

            st.rerun()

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
    fallback_marker = (
        "Live web research is temporarily unavailable because "
        "the Tavily plan usage limit was reached."
    )

    if fallback_marker in report:
        st.caption(
            "Live web research is temporarily unavailable because "
            "the Tavily plan usage limit was reached. "
            "This brief was generated using the local model. "
            "Always verify important claims against original "
            "sources before publishing."
        )
    else:
        st.caption(
            "Research generated from live web sources. "
            "Always verify important claims against the "
            "original sources before publishing."
        )
