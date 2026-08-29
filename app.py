import streamlit as st

# Initialize Database
from database import database

# Sidebar
from components.sidebar import show_sidebar


# ======================================================
# PAGE CONFIG
# ======================================================

st.set_page_config(
    page_title="AI Creator Studio",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ======================================================
# SIDEBAR
# ======================================================

selected = show_sidebar()


# ======================================================
# DASHBOARD
# ======================================================

if selected == "Dashboard":

    from views.dashboard import show_dashboard

    show_dashboard()


# ======================================================
# TRENDING
# ======================================================

elif selected == "Trending":

    from views.trending import show_trending

    show_trending()


# ======================================================
# RESEARCH
# ======================================================

elif selected == "Research":

    from views.research import show_research

    show_research()


# ======================================================
# STORY PLANNER
# ======================================================

elif selected == "Story Planner":

    from views.story_planner import show_story_planner

    show_story_planner()


# ======================================================
# SCRIPT GENERATOR
# ======================================================

elif selected == "Script Generator":

    from views.script_generator import show_script_generator

    show_script_generator()


# ======================================================
# SEO OPTIMIZER
# ======================================================

elif selected == "SEO Optimizer":

    from views.seo import show_seo

    show_seo()


# ======================================================
# THUMBNAIL CREATOR
# ======================================================

elif selected == "Thumbnail Creator":

    from views.thumbnail_creator import show_thumbnail_creator

    show_thumbnail_creator()


# ======================================================
# VIDEO CREATOR
# ======================================================

elif selected == "Video Creator":

    from views.video_creator import show_video_creator

    show_video_creator()


# ======================================================
# ANALYTICS
# ======================================================

elif selected == "Analytics":

    from views.analytics import show_analytics

    show_analytics()


# ======================================================
# HISTORY
# ======================================================

elif selected == "History":

    from views.history import show_history

    show_history()


# ======================================================
# SETTINGS
# ======================================================

elif selected == "Settings":

    from views.settings import show_settings

    show_settings()