from streamlit_option_menu import option_menu
import streamlit as st


def show_sidebar():
    with st.sidebar:
        st.image(
            "https://img.icons8.com/fluency/96/video-editing.png",
            width=70
        )

        st.markdown("## 🎬 AI Creator Studio")
        st.caption("AI-Powered Multi-Agent YouTube Automation Platform")
        st.markdown("---")

        selected = option_menu(
            menu_title=None,
            options=[
                "Dashboard",
                "Trending",
                "Research",
                "Story Planner",
                "Script Generator",
                "SEO Optimizer",
                "Thumbnail Creator",
                "Voice Creator",
                "Video Creator",
                "Analytics",
                "History",
                "Settings"
            ],
            icons=[
                "house-fill",
                "fire",
                "search",
                "diagram-3-fill",
                "pencil-square",
                "graph-up-arrow",
                "image-fill",
                "mic-fill",
                "camera-video-fill",
                "bar-chart-fill",
                "clock-history",
                "gear-fill"
            ],
            menu_icon="robot",
            default_index=0,
            styles={
                "container": {
                    "padding": "5!important",
                    "background-color": "#0E1117"
                },
                "icon": {
                    "color": "#FF4B4B",
                    "font-size": "18px"
                },
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "3px",
                    "--hover-color": "#262730",
                },
                "nav-link-selected": {
                    "background-color": "#FF4B4B",
                    "color": "white",
                    "font-weight": "bold",
                }
            }
        )

        st.markdown("---")

        st.markdown("### 🎯 Workflow")

        st.markdown("""
1️⃣ Research

⬇️

2️⃣ Story Planner

⬇️

3️⃣ Script Generator

⬇️

4️⃣ SEO Optimizer

⬇️

5️⃣ Thumbnail Creator

⬇️

6️⃣ Voice Creator

⬇️

7️⃣ Video Creator
""")

        st.markdown("---")
        st.caption("🚀 AI Creator Studio v2.0")

    return selected