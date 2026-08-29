import streamlit as st
from database.session import get_topic

def show_dashboard():
    st.title("🏠 Dashboard")

    st.write("Welcome to AI Creator Studio 👋")
    topic = get_topic()

    if topic:
        st.info(f"📝 Current Topic: {topic}")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Scripts", 0)

    with col2:
        st.metric("Research", 0)

    with col3:
        st.metric("Videos", 0)

    with col4:
        st.metric("Trending", 0)

    st.divider()

    st.subheader("🔥 Trending Topics")

    st.write("- Artificial Intelligence")
    st.write("- ChatGPT")
    st.write("- Python")
    st.write("- Google Gemini")
    st.write("- Machine Learning")

    st.divider()

    st.subheader("⚡ Quick Actions")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.button("🔍 Research Topic", use_container_width=True)

    with c2:
        st.button("✍️ Generate Script", use_container_width=True)

    with c3:
        st.button("🎬 Create Video", use_container_width=True)