import streamlit as st

def show_settings():
    st.title("⚙️ Settings")

    st.write("Configure AI Creator Studio.")

    st.selectbox(
        "Select LLM",
        ["Gemini", "OpenAI", "Claude"]
    )

    st.checkbox("Enable SEO Optimization", value=True)

    st.checkbox("Enable Quality Verification", value=True)

    st.button("Save Settings")