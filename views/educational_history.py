import streamlit as st
from pathlib import Path
from database.educational_store import projects, load, delete_educational_project
from stem_engine.educational_workflow import get_workflow, persist_current, WORKFLOW_KEY

STAGE_PAGES = (("research", "Research"), ("story_plan", "Story Planner"), ("script", "Script Generator"), ("seo", "SEO Optimizer"), ("thumbnail", "Thumbnail Creator"), ("voice", "Voice Creator"), ("video", "Video Creator"))

def next_stage(w):
    return next((page for key, page in STAGE_PAGES if not w.get(key)), "Video Creator")

def matches(w, query, status):
    return query.casefold().strip() in str(w.get("topic", "")).casefold() and (status == "All" or bool(w.get("video")) == (status == "Completed"))

def show_educational_history():
    current = get_workflow(st.session_state)
    if current.get("story_plan") and not current.get("project_id"):
        if st.button("Save current educational production", key="save_existing_edu"):
            try:
                persist_current(st.session_state)
                st.rerun()
            except Exception as exc: st.error(str(exc))
    query = st.text_input("Search STEM projects", key="edu_history_query")
    status = st.selectbox("STEM completion status", ["All", "Completed", "In progress"], key="edu_history_status")
    count = 0
    for row in projects():
        pid = row["workflow_id"]
        try: w = load(pid)
        except (KeyError, ValueError): continue
        if not matches(w, query, status): continue
        count += 1
        video = w.get("video") or {}
        active = current.get("workflow_id") == pid
        with st.expander(f"📂 {row['topic']} | {'Completed' if video else 'In progress'} | {pid[:8]}"):
            st.caption(f"Updated: {row['updated_at']} | {w.get('settings', {}).get('level', '')} | {w.get('settings', {}).get('dimension', '')}")
            st.caption("Production completed" if video else "Next suggested stage: " + next_stage(w))
            for key, page in STAGE_PAGES:
                st.write(f"{page}: {'Saved' if w.get(key) else 'Pending'}")
            if video:
                path = Path(video.get("final_video") or "")
                if path.is_file():
                    if st.checkbox("Show video preview", key=f"edu_preview_{pid}"):
                        st.video(str(path), width=420)
                        st.download_button("Download video", path.read_bytes(), file_name="final_video.mp4", mime="video/mp4", key=f"edu_download_{pid}")
                else: st.warning("Saved video file is missing.")
            if st.button("Open project", key=f"edu_open_{pid}"):
                st.session_state[WORKFLOW_KEY] = w
                saved = w.get("research") or {}
                st.session_state["research_report"] = saved.get("report", "")
                st.session_state["research_topic"] = w.get("topic", "")
                st.session_state["research_metrics"] = saved.get("metrics", {})
                st.session_state["active_production_mode"] = "STEM Educational Animation"
                st.session_state["story_production_mode"] = "STEM Educational Animation"
                for key in ("thumbnail_package", "thumbnail_source_key", "thumbnail_image_path", "thumbnail_selected_concept"):
                    st.session_state.pop(key, None)
                st.success("Completed project loaded." if video else "Project loaded. Select " + next_stage(w) + " in the sidebar.")
            if active:
                st.caption("Active project — open another project before deleting this record.")
            elif st.checkbox("Confirm removal of saved record (media files retained)", key=f"edu_confirm_{pid}"):
                if st.button("Delete STEM record", key=f"edu_delete_{pid}"):
                    if delete_educational_project(pid): st.rerun()
                    else: st.warning("Record already removed.")
    if not count: st.info("No matching STEM projects.")
