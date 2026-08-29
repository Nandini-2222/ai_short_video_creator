import streamlit as st

def show_analytics():
    st.title("📊 Analytics Dashboard")

    col1, col2, col3 = st.columns(3)

    col1.metric("Videos Created", 0)
    col2.metric("Scripts Generated", 0)
    col3.metric("Research Queries", 0)

    st.info("Analytics will be available after generating content.")