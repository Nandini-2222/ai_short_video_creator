import streamlit as st

from database.database import (
    get_projects,
    get_project,
    delete_project
)

from database.session import (
    save_project_id,
    save_topic,
    save_research,
    save_story_plan,
    save_script,
    save_seo,
    save_thumbnail,
    save_video
)


def show_history():

    st.title("📜 Project History")

    projects = get_projects()

    if not projects:
        st.info("No Projects Found")
        return

    for project in projects:

        project_id = project[0]
        topic = project[1]
        created = project[2]

        with st.expander(f"📂 {topic}"):

            st.caption(f"Created : {created}")

            col1, col2, col3 = st.columns(3)

            # ------------------------------------
            # Open Project
            # ------------------------------------

            with col1:

                if st.button(
                    "📖 Open Project",
                    key=f"open_{project_id}",
                    use_container_width=True
                ):

                    data = get_project(project_id)

                    save_project_id(data[0])
                    save_topic(data[1])
                    save_research(data[2] or "")
                    save_story_plan(data[3] or "")
                    save_script(data[4] or "")
                    save_seo(data[5] or "")
                    save_thumbnail(data[6] or "")
                    save_video(data[7] or "")

                    st.success("✅ Project Loaded!")

            # ------------------------------------
            # Preview
            # ------------------------------------

            with col2:

                if st.button(
                    "👀 Preview",
                    key=f"preview_{project_id}",
                    use_container_width=True
                ):

                    data = get_project(project_id)

                    if data[2]:
                        st.subheader("📄 Research")
                        st.text_area(
                            "Research",
                            data[2],
                            height=220,
                            key=f"research_{project_id}"
                        )

                    if data[3]:
                        st.subheader("📖 Story Plan")
                        st.text_area(
                            "Story Plan",
                            data[3],
                            height=220,
                            key=f"story_{project_id}"
                        )

                    if data[4]:
                        st.subheader("🎬 Script")
                        st.text_area(
                            "Script",
                            data[4],
                            height=220,
                            key=f"script_{project_id}"
                        )

                    if data[5]:
                        st.subheader("🚀 SEO")
                        st.text_area(
                            "SEO",
                            data[5],
                            height=220,
                            key=f"seo_{project_id}"
                        )

            # ------------------------------------
            # Delete
            # ------------------------------------

            with col3:

                if st.button(
                    "🗑 Delete",
                    key=f"delete_{project_id}",
                    use_container_width=True
                ):

                    delete_project(project_id)

                    st.success("Deleted Successfully")

                    st.rerun()