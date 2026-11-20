"""
SWARAM // AI AUDIO COGNITION DASHBOARD
Streamlit application implementing SonarGrid HTML5 Canvas engine & Midnight Terminal Aesthetic.
"""

import json
import os
import streamlit as st
from src.chapters import get_embedding_model
from src.emotion import get_emotion_model
from src.pipeline import list_cached_analyses, process_audio
from src.titling import get_titling_model
from src.transcribe import get_transcribe_model
from src.ui import (
    inject_sonar_grid,
    inject_theme,
    render_audio_player,
    render_chapter_timeline,
    render_editorial_hero,
    render_emotional_trajectory,
    render_executive_brief,
    render_export_buttons,
    render_inflection_radar,
    render_speech_dynamics,
    render_system_profiler,
    render_telemetry_bar,
    render_transcript_search,
)

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & THEME INJECTION
# -----------------------------------------------------------------------------
st.set_page_config(page_title="SWARAM // Signals, not noise.", page_icon="🎙️", layout="wide", initial_sidebar_state="collapsed")
inject_theme()
inject_sonar_grid()
render_editorial_hero()

# -----------------------------------------------------------------------------
# RESOURCE CACHING & SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def warm_models():
    return get_transcribe_model(), get_emotion_model(), get_embedding_model(), get_titling_model()

warm_models()

for key, default in [("active_audio_path", None), ("active_audio_name", None), ("pipeline_results", None)]:
    if key not in st.session_state:
        st.session_state[key] = default

# -----------------------------------------------------------------------------
# CACHED ANALYZED VAULT SWITCHER
# -----------------------------------------------------------------------------
cached_vault = list_cached_analyses()
if cached_vault:
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.4rem;">RECENT SESSIONS // VAULT</div>', unsafe_allow_html=True)
    v_col1, v_col2 = st.columns([5, 2])
    with v_col1:
        chosen_idx = st.selectbox(
            "RECENT SESSIONS // VAULT",
            options=range(len(cached_vault)),
            format_func=lambda i: f"VAULT // {cached_vault[i]['file_name']} ({cached_vault[i]['duration_seconds']}s • {cached_vault[i]['dominant_tone'].upper()}) - {cached_vault[i]['first_chapter_title']}",
            label_visibility="collapsed",
        )
    with v_col2:
        if st.button("RESTORE SESSION", type="secondary", use_container_width=True):
            entry = cached_vault[chosen_idx]
            with open(entry["cache_path"], "r", encoding="utf-8") as f:
                st.session_state.pipeline_results = json.load(f)
            meta = st.session_state.pipeline_results.get("metadata", {})
            st.session_state.active_audio_name = meta.get("file_name", entry["file_name"])
            st.session_state.active_audio_path = meta.get("file_path", None)
            st.rerun()

# -----------------------------------------------------------------------------
# INPUT STAGE & PRECISION CONTROLS
# -----------------------------------------------------------------------------
ctrl_col1, ctrl_col2 = st.columns([5, 3], gap="medium")
with ctrl_col1:
    tab_upload, tab_mic = st.tabs(["📁 UPLOAD AUDIO STREAM", "🎙️ LIVE MIC CAPTURE"])
    with tab_upload:
        up_c1, up_c2 = st.columns([3, 2], gap="small")
        with up_c1:
            uploaded_file = st.file_uploader("AUDIO STREAM", type=["wav", "mp3", "m4a", "ogg", "flac"], label_visibility="collapsed")
        with up_c2:
            if st.button("LOAD SAMPLE PODCAST", type="secondary", use_container_width=True):
                sample_path = os.path.join("data", "samples", "sample.wav")
                if os.path.exists(sample_path):
                    st.session_state.active_audio_path = sample_path
                    st.session_state.active_audio_name = "sample.wav"
                    st.session_state.pipeline_results = None
                    st.rerun()
    with tab_mic:
        mic_audio = st.audio_input("Record voice stream", label_visibility="collapsed")

with ctrl_col2:
    precision_label = st.radio("COGNITION ENGINE PRECISION", options=["FAST // TINY", "BALANCED // BASE", "ACCURATE // SMALL"], index=1, horizontal=True)
    model_size_map = {"FAST // TINY": "tiny", "BALANCED // BASE": "base", "ACCURATE // SMALL": "small"}
    selected_model_size = model_size_map[precision_label]

# Ingest audio from upload or live microphone capture
upload_dir = os.path.join("data", "uploads")
for src, name in [(uploaded_file, getattr(uploaded_file, "name", None)), (mic_audio, "live_mic_capture.wav")]:
    if src is not None and getattr(src, "size", 0) > 0:
        os.makedirs(upload_dir, exist_ok=True)
        saved_path = os.path.join(upload_dir, name)
        with open(saved_path, "wb") as f:
            f.write(src.getbuffer())
        if st.session_state.active_audio_path != saved_path or st.session_state.active_audio_name != name:
            st.session_state.active_audio_path, st.session_state.active_audio_name = saved_path, name
            st.session_state.pipeline_results = None

# -----------------------------------------------------------------------------
# AUDIO DECK & PIPELINE EXECUTION
# -----------------------------------------------------------------------------
if st.session_state.active_audio_path and os.path.exists(st.session_state.active_audio_path):
    chapters = st.session_state.pipeline_results.get("chapters", []) if st.session_state.pipeline_results else []
    render_audio_player(st.session_state.active_audio_path, st.session_state.active_audio_name, chapters=chapters)

    trigger_col, _ = st.columns([2, 3])
    with trigger_col:
        analyze_clicked = st.button("ANALYZE AUDIO STREAM", type="primary", use_container_width=True)

    if analyze_clicked:
        with st.status("EXECUTING COGNITION PIPELINE...", expanded=True) as status_box:
            def on_stage(stage_num: int, message: str):
                st.write(f"`{message}`")
                status_box.update(label=f"EXECUTING COGNITION PIPELINE... {message}")

            try:
                results = process_audio(
                    st.session_state.active_audio_path,
                    use_cache=True,
                    model_size=selected_model_size,
                    stage_callback=on_stage,
                )
                status_box.update(label="NEURAL COGNITION COMPLETE // SIGNALS EXTRACTED", state="complete", expanded=False)
                st.session_state.pipeline_results = results
            except Exception as e:
                status_box.update(label="ERROR // Pipeline failed", state="error")
                st.error(f"Error during audio processing: {str(e)}")

# -----------------------------------------------------------------------------
# RESULTS DISPLAY & TELEMETRY
# -----------------------------------------------------------------------------
if st.session_state.pipeline_results:
    data = st.session_state.pipeline_results
    st.markdown("<hr style='border-color: rgba(247, 249, 250, 0.12); margin: 2rem 0;'>", unsafe_allow_html=True)

    # 1. Telemetry Bar, Latency Profiler, Speech Dynamics, and Executive Brief
    render_telemetry_bar(data)
    render_system_profiler(data)
    render_speech_dynamics(data)
    render_executive_brief(data)
    render_emotional_trajectory(data)
    render_inflection_radar(data)

    # 2. Chapter Timeline Feed & Transcript Drawer
    left_feed, right_side = st.columns([5, 3], gap="large")
    with left_feed:
        render_chapter_timeline(data.get("chapters", []))
    with right_side:
        render_transcript_search(data.get("transcript", []))
        render_export_buttons(data, st.session_state.active_audio_name)
