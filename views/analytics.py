import streamlit as st
from database.educational_store import counts

def show_analytics():
    st.title("📊 Analytics Dashboard")
    data = counts()
    st.caption("Saved project totals across both production modes. Research counts projects with saved research, not individual web requests.")
    a,b,c = st.columns(3)
    a.metric("Videos Created", data["video"])
    b.metric("Scripts Generated", data["script"])
    c.metric("Projects with Research", data["research"])
    st.subheader("Educational production")
    a,b,c = st.columns(3)
    a.metric("STEM Projects", data["projects"])
    b.metric("Saved Scenes", data["scenes"])
    c.metric("Total Video Duration", f"{data['duration']:.1f}s")
    st.caption("Counts reflect current saved assets, not historical generation attempts or YouTube audience analytics.")
