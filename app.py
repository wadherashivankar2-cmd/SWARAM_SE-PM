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
from src.translator import get_supported_languages, translate_analysis_result
from src.ui import (
    inject_theme,
    render_action_bar,
    render_audio_player,
    render_designer_sidebar,
    render_diagnostics_drawer,
    render_editorial_hero,
    render_fullscreen_notes_studio,
    render_neural_pipeline_strip,
    render_signal_ribbon,
    render_sonar_grid,
)

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & THEME INJECTION
# -----------------------------------------------------------------------------
st.set_page_config(page_title="SWARAM // Signals, not noise.", page_icon="🎙️", layout="wide", initial_sidebar_state="expanded")
studio_cfg = render_designer_sidebar()
inject_theme(studio_cfg["theme"], studio_cfg["font_scale"])
render_sonar_grid(**studio_cfg["grid"])
st.markdown('<span id="top" style="display:none;"></span>', unsafe_allow_html=True)
render_editorial_hero()
render_neural_pipeline_strip()

# -----------------------------------------------------------------------------
# RESOURCE CACHING & SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def warm_models():
    return get_transcribe_model(), get_emotion_model(), get_embedding_model(), get_titling_model()

warm_models()

for key, default in [("active_audio_path", None), ("active_audio_name", None), ("pipeline_results", None), ("show_notes_studio", False), ("selected_language", "en")]:
    if key not in st.session_state:
        st.session_state[key] = default

is_notes_mode = bool(st.session_state.get("show_notes_studio", False) and st.session_state.get("pipeline_results"))

# -----------------------------------------------------------------------------
# MUTUALLY EXCLUSIVE WORKSPACE ROUTING
# -----------------------------------------------------------------------------
if not is_notes_mode:
    # 1. Cached Analyzed Vault Switcher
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

    # 2. Input Stage & Precision Controls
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

    # 3. Audio Player Deck & Pipeline Trigger
    if st.session_state.active_audio_path and os.path.exists(st.session_state.active_audio_path):
        chapters = st.session_state.pipeline_results.get("chapters", []) if st.session_state.pipeline_results else []
        g = studio_cfg["grid"]
        render_audio_player(st.session_state.active_audio_path, st.session_state.active_audio_name, chapters=chapters, accent_color=g["dot_color"], surface_color=g.get("surface_color", "#131622"), border_color=g.get("border_color", "#1F2437"))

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

    # 4. Results Metrics, Telemetry Ribbon, Action Bar & Diagnostics Drawer
    if st.session_state.pipeline_results:
        data = st.session_state.pipeline_results
        st.markdown("<hr style='border-color: var(--color-b-border); margin: 2rem 0 1.25rem 0;'>", unsafe_allow_html=True)
        render_signal_ribbon(data)
        current_lang = st.session_state.get("selected_language", "en")
        display_data = translate_analysis_result(data, current_lang)
        render_action_bar(display_data, st.session_state.active_audio_name)
        render_diagnostics_drawer(data)
else:
    # Dedicated, Closable Notes & Modules Workspace (Only)
    data = st.session_state.pipeline_results
    current_lang = st.session_state.get("selected_language", "en")
    display_data = translate_analysis_result(data, current_lang)
    render_fullscreen_notes_studio(display_data, studio_cfg["theme"], st.session_state.active_audio_name, get_supported_languages())
