import streamlit as st

# Initialize Database
from database import database

# Sidebar
from components.sidebar import show_sidebar

# PAGE CONFIG
st.set_page_config(
    page_title="AI Creator Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

selected = show_sidebar()

if selected == "Dashboard":
    from views.dashboard import show_dashboard
    show_dashboard()

elif selected == "Trending":
    from views.trending import show_trending
    show_trending()

elif selected == "Research":
    from views.research import show_research
    show_research()

elif selected == "Story Planner":
    from views.story_planner import show_story_planner
    show_story_planner()

elif selected == "Script Generator":
    from views.script_generator import show_script_generator
    show_script_generator()

elif selected == "SEO Optimizer":
    from views.seo import show_seo
    show_seo()

elif selected == "Thumbnail Creator":
    from views.thumbnail import show_thumbnail
    show_thumbnail()

elif selected == "Voice Creator":
    from views.voice import render_voice
    render_voice()

elif selected == "Video Creator":
    from views.video_creator import show_video_creator
    show_video_creator()

elif selected == "Analytics":
    from views.analytics import show_analytics
    show_analytics()

elif selected == "History":
    from views.history import show_history
    show_history()

elif selected == "Settings":
    from views.settings import show_settings
    show_settings()
