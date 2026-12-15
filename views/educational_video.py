"""Streamlit interface for the adaptive educational video engine."""

# ADAPTIVE_STREAMLIT_INTEGRATION_V1

import json
import time
from pathlib import Path

import streamlit as st

RESULT_KEY = "educational_video_result"


def render_educational_video(default_topic=""):
    from stem_engine.educational_workflow import get_workflow, save_workflow_stage
    from stem_engine.adaptive_pipeline import render_adaptive_video
    st.subheader("Dynamic Educational Animation")
    workflow = get_workflow(st.session_state)
    st.write(workflow["topic"])
    voice = workflow.get("voice")
    if not voice or voice.get("status") != "voice_prepared":
        st.warning("Complete educational Script Generator and Voice Creator first.")
        return
    st.caption("Rendering reuses the prepared script and narration. No new script or voice generation.")

    # PHASE16B1_RECOVERY_REPORT

    summary_report = (
        voice.get("post_duration_summary_report") or {}
    )

    if summary_report:

        with st.expander(
            "Final Narration Validation",
            expanded=bool(
                summary_report.get("requires_review")
            ),
        ):

            for key, label in [
                ("content", "Final content"),
                ("voice_ready", "Voice-ready narration"),
            ]:

                coverage = summary_report.get(key) or {}

                if coverage.get("applicable"):

                    ratio = float(
                        coverage.get("coverage_ratio", 0)
                    )

                    st.metric(
                        label + " summary coverage",
                        f"{ratio * 100:.0f}%",
                    )

                    if coverage.get("missing"):

                        st.write(
                            "Missing concepts:",
                            coverage["missing"],
                        )

            if summary_report.get("requires_review"):

                st.warning(
                    "Summary coverage changed during duration "
                    "management. Review the final narration "
                    "before rendering."
                )

            else:

                st.caption(
                    "No missing assigned summary concepts "
                    "were detected where coverage was applicable."
                )

            pass  # Scientific review UI removed

    from stem_engine.scientific_review_gate import (
        production_review_status, content_fingerprint
    )
    from stem_engine.educational_workflow import save_scientific_review
    review = production_review_status(voice)
    if review not in ("registered_profile_review_exempt", "human_review_approved"):
        pass  # Scientific review UI removed
        package = voice["voice_ready"]
        fingerprint = content_fingerprint(package)
        from stem_engine.production_mechanism_bridge import production_candidates
        candidates = production_candidates(package)
        checked = []
        pass  # Scientific review UI removed
        st.caption("If a scene is incorrect, regenerate the script and narration before approval. Approval is a human review record, not automated verification.")
    elif review == "human_review_approved":
        st.success("Scientific content review recorded.")
    else:
        st.caption("Registered topic profile: manual review gate not required; factual accuracy is not independently verified.")
    if st.button("Render Educational Video", type="primary", key="staged_edu_render", disabled=False):
        progress = st.progress(0.0)
        def notify(event):
            progress.progress(max(0.0, min(1.0, (float(event.get("progress", 0))-0.6)/0.4)))
        try:
            with st.spinner("Rendering animations and assembling video..."):
                from stem_engine.voice_approval_guard import approval_error
                voice_error = approval_error(st.session_state, voice)
                if voice_error:
                    st.warning(voice_error)
                    return
                result = render_adaptive_video(voice, progress_callback=notify)
            if result.get("status") != "adaptive_video_ready" or not Path(result["final_video"]).is_file():
                raise RuntimeError("Final video unavailable.")
            save_workflow_stage(st.session_state, "animation", {"completed": True})
            save_workflow_stage(st.session_state, "video", result)
            progress.progress(1.0)
        except Exception as exc:
            st.error(str(exc))
            st.info("Approved voice remains available for rendering retry.")
    result = get_workflow(st.session_state).get("video")
    if result:
        render_educational_result(result)


def render_educational_result(result):

    st.divider()

    if result.get("status") != "adaptive_video_ready":

        st.error("Educational video generation failed.")

        st.code(
            str(result.get("error", "Unknown error")),
            language="text",
        )

        st.caption(
            "Check the terminal for pipeline logs "
            "and saved checkpoint locations."
        )

        return

    path = Path(result["final_video"])

    if not path.is_file():

        st.error("The generated video file is unavailable.")
        return

    report = result.get("pipeline_report", {})

    duration_report = report.get(
        "automatic_duration_report", {}
    )

    scenes = result.get("scenes", [])

    st.success("Educational video is ready!")

    st.subheader(
        report.get("topic")
        or result.get("topic")
        or "Educational Video"
    )

    actual = float(result["final_video_duration"])
    target = float(result["target_duration"])

    a, b, c, d = st.columns(4)

    a.metric("Actual Duration", f"{actual:.2f} sec")
    b.metric("Target Duration", f"{target:.0f} sec")
    c.metric("Scenes", len(scenes))
    d.metric(
        "Scientific Scenes",
        report.get("scientific_scene_count", 0),
    )

    if duration_report.get("final_video_within_tolerance"):

        st.success(
            "Final video duration is within the "
            "permitted 5% tolerance."
        )

    st.write(
        "**Requested dimension:**",
        report.get("requested_dimension", "auto"),
    )

    st.write(
        "**Content AI calls reported:**",
        report.get("content_ai_calls_reported", "Unavailable"),
    )

    st.markdown("### Final Video Preview")

    preview_width = st.select_slider("Preview width", options=[320, 440, 560, 680], value=440, key="edu_preview_width")
    from stem_engine.segment_captions import build_vtt
    try:
        captions = build_vtt(result)
    except (KeyError, ValueError, TypeError) as exc:
        captions = None
        st.caption(f"Captions unavailable: {exc}")
    # CAPTION_SAFE_PREVIEW_V1
    show_captions = st.checkbox(
        "Show captions over video",
        value=False,
        key="edu_show_video_captions",
        disabled=not bool(captions),
        help="Captions are disabled by default to keep scientific diagrams and equations visible."
    )

    st.video(
        str(path),
        width=preview_width,
        subtitles=(
            captions.encode("utf-8")
            if captions and show_captions
            else None
        )
    )

    if captions:
        st.caption(
            "Captions are optional. Keep them disabled "
            "for an unobstructed animation preview."
        )

        with st.expander("Read narration below video"):
            for scene in result.get("scenes", []):
                st.markdown(
                    f"**Scene {scene.get('scene_number', '')} "
                    f"- {scene.get('scene_title', '')}**"
                )
                st.write(scene.get("narration", ""))

    if captions:
        st.download_button("Download narration captions (VTT)", captions, file_name="captions.vtt", mime="text/vtt", key="edu_vtt_download")

    from stem_engine.video_quality_export import QUALITIES, export_video
    quality = st.selectbox("Export quality", list(QUALITIES), index=1, key="edu_export_quality")
    st.caption("Full HD is upscaled from the native render. Captions remain a separate VTT file.")
    export_key = (str(path.resolve()), path.stat().st_mtime_ns, quality)
    if st.button("Prepare selected export", key="edu_prepare_export"):
        try:
            with st.spinner("Preparing video export..."):
                exported = export_video(path, quality)
            st.session_state["edu_quality_export"] = (export_key, str(exported))
        except Exception as exc:
            st.error(f"Export failed: {exc}")
    saved = st.session_state.get("edu_quality_export")
    if saved and saved[0] == export_key and Path(saved[1]).is_file():
        selected = Path(saved[1])
        st.download_button("Download selected quality", selected.read_bytes(), file_name=selected.name, mime="video/mp4", key="edu_quality_download")

    st.download_button(
        "Download Educational Video",
        data=path.read_bytes(),
        file_name=path.name,
        mime="video/mp4",
        use_container_width=True,
        key="edu_download_final",
    )

    with st.expander("Scene Narration and Animation Details"):

        for scene in scenes:

            number = scene.get("scene_number")

            st.markdown(
                f"**Scene {number}: "
                f"{scene.get('scene_title', '')}**"
            )

            st.write(
                scene.get("narration", "")
            )

            st.caption(
                f"Role: {scene.get('role', 'Unknown')} | "
                f"Duration: "
                f"{float(scene.get('duration_seconds') or 0):.2f}s"
            )

            route = scene.get("scientific_route") or {}

            if route:
                st.json(route)

            st.divider()

    paths = result.get("visual_paths", [])

    if paths:

        with st.expander("Preview Individual Animated Scenes"):

            st.caption(
                "Individual renders contain visuals. "
                "Narration is included in the final video."
            )

            for index, value in enumerate(paths, start=1):

                scene_path = Path(value)

                if scene_path.is_file():

                    st.write(f"Scene {index}")
                    st.video(str(scene_path), width=260)

    with st.expander("Visual Quality Review"):

        from stem_engine.visual_quality_engine import (
            detect_sentence_repetition,
        )

        warnings = detect_sentence_repetition(scenes)

        if warnings:

            st.warning(
                f"{len(warnings)} potential repeated "
                "explanations detected."
            )

            st.json(warnings)

        else:

            st.info("No sentence repetition flagged.")

        for scene in scenes:

            minimum = (
                7.0
                if scene.get("role") == "introduction"
                else 5.0
            )

            actual_scene = float(
                scene.get("duration_seconds") or 0
            )

            if actual_scene < minimum:

                st.warning(
                    f"Scene {scene.get('scene_number')} "
                    f"is shorter than the preferred "
                    f"{minimum:.0f}-second pacing target."
                )

    with st.expander("Technical Generation Report"):

        st.caption(
            "Scientific factual accuracy and complete "
            "semantic alignment require manual review."
        )

        st.write(
            "**Execution time:**",
            report.get("total_execution_seconds"),
            "seconds",
        )

        st.write(
            "**Checkpoint directory:**",
            report.get("run_directory"),
        )

        st.json(report)

        st.download_button(
            "Download Generation Report",
            data=json.dumps(
                result,
                indent=2,
                ensure_ascii=False,
                default=str,
            ),
            file_name="educational_report.json",
            mime="application/json",
            key="edu_download_report",
        )
