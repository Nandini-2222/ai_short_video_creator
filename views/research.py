import streamlit as st

from agents.research_agent import research_topic

from database.database import save_project

from database.session import (
    save_topic,
    save_research,
    save_project_id,
    get_topic,
)


def show_research():

    st.title("🔍 AI Research Agent")

    st.caption(
        "Generate detailed research reports powered by AI + Live Web Search"
    )

    # ==================================================
    # LOAD TOPIC
    # ==================================================

    saved_topic = get_topic()

    topic = st.text_input(
        "Enter Topic",
        value=saved_topic,
        placeholder="Example: AI Teachers, Tesla Robot, iPhone 18...",
    )

    if saved_topic:

        st.success(
            "✅ Topic imported successfully from Trending page."
        )

    st.markdown("---")

    # ==================================================
    # RESEARCH BUTTON
    # ==================================================

    if st.button(
        "🚀 Generate Research Report",
        use_container_width=True,
        type="primary",
    ):

        if topic.strip() == "":

            st.warning(
                "Please enter a topic."
            )

            return

        # ==================================================
        # SAVE TOPIC
        # ==================================================

        save_topic(
            topic.strip()
        )

        # ==================================================
        # GENERATE RESEARCH
        # ==================================================

        with st.spinner(
            "🔎 Researching latest information from the web..."
        ):

            try:

                summary = research_topic(
                    topic.strip()
                )

            except Exception as e:

                st.error(
                    "Unable to generate research."
                )

                st.exception(e)

                return

        # ==================================================
        # VALIDATE RESULT
        # ==================================================

        if not summary:

            st.error(
                "❌ Research Agent returned an empty report."
            )

            return

        # ==================================================
        # SAVE TO SESSION
        # ==================================================

        save_research(
            summary
        )

        # ==================================================
        # SAVE PROJECT
        # ==================================================

        project_id = save_project(
            topic.strip(),
            summary,
        )

        save_project_id(
            project_id
        )

        # ==================================================
        # SUCCESS
        # ==================================================

        st.success(
            f"✅ Research saved to Project #{project_id}"
        )

        st.info(
            f"📌 Research Topic: {topic.strip()}"
        )

        # ==================================================
        # REPORT
        # ==================================================

        st.markdown(
            "## 📄 Research Report"
        )

        st.markdown(
            summary
        )

        # ==================================================
        # DOWNLOAD
        # ==================================================

        st.download_button(
            label="💾 Download Research",
            data=summary,
            file_name=(
                f"{topic.strip().replace(' ', '_')}_research.md"
            ),
            mime="text/markdown",
            use_container_width=True,
        )