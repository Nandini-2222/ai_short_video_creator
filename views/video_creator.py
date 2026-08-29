import streamlit as st

def show_video_creator():
    st.title("🎬 Video Creator")

    st.write("Generate AI-powered short videos from scripts.")

    uploaded_script = st.file_uploader(
        "Upload Script (Optional)",
        type=["txt"]
    )

    if st.button("Create Video", use_container_width=True):
        st.success("Video Generation Module will be connected here.")