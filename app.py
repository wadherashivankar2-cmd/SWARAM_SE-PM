"""
SWARAM // AI AUDIO COGNITION DASHBOARD
Streamlit application implementing "dope.security" Midnight Terminal Aesthetic.
"""

import json
import os
import tempfile
from typing import Any, Dict, List, Optional
import streamlit as st
from src.chapters import get_embedding_model
from src.emotion import get_emotion_model
from src.pipeline import process_audio
from src.titling import get_titling_model
from src.transcribe import get_transcribe_model

# -----------------------------------------------------------------------------
# STREAMLIT RESOURCE CACHING (PERSISTENT MODELS IN MEMORY)
# -----------------------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_cached_whisper():
    """Cache Faster-Whisper model in Streamlit process memory."""
    return get_transcribe_model()


@st.cache_resource(show_spinner=False)
def get_cached_emotion():
    """Cache DistilRoBERTa emotion classifier in Streamlit process memory."""
    return get_emotion_model()


@st.cache_resource(show_spinner=False)
def get_cached_embeddings():
    """Cache Sentence-Transformers model in Streamlit process memory."""
    return get_embedding_model()


@st.cache_resource(show_spinner=False)
def get_cached_titling():
    """Cache Flan-T5 titling model and tokenizer in Streamlit process memory."""
    return get_titling_model()


# Set Streamlit Page Configuration
st.set_page_config(
    page_title="SWARAM // AI Audio Cognition",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# DESIGN SYSTEM: Midnight Terminal Aesthetic CSS
# -----------------------------------------------------------------------------
TERMINAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600&family=Inter:wght@300;400;500;600;700&display=swap');

/* Canvas & Global Reset */
html, body, [data-testid="stAppViewContainer"], .main {
    background-color: #090909 !important;
    color: #F7F9FA !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

[data-testid="stHeader"] {
    background-color: rgba(9, 9, 9, 0.8) !important;
    backdrop-filter: blur(8px) !important;
}

/* Hairline borders & Translucent Surfaces */
.stMarkdown, div[data-testid="stVerticalBlock"] > div {
    color: #F7F9FA;
}

/* Hero Terminal Banner */
.hero-container {
    border-bottom: 1px solid rgba(247, 249, 250, 0.12);
    padding: 1.5rem 0 1.25rem 0;
    margin-bottom: 2rem;
}

.hero-title {
    font-family: 'Fira Code', monospace;
    font-size: 1.6rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #F7F9FA;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.hero-sub {
    font-family: 'Fira Code', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9CA3AF;
    margin-top: 0.4rem;
}

.signal-dot {
    width: 9px;
    height: 9px;
    background-color: #8B5CF6;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 10px #8B5CF6;
}

/* Surface Containers */
.terminal-card {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(247, 249, 250, 0.12);
    border-radius: 4px;
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.15s ease;
}

.terminal-card:hover {
    border-color: rgba(139, 92, 246, 0.45);
}

.card-header-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    flex-wrap: wrap;
    gap: 0.5rem;
}

/* Monospace Badges & Stamps */
.mono-stamp {
    font-family: 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #9CA3AF;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(247, 249, 250, 0.1);
    padding: 0.25rem 0.6rem;
    border-radius: 2px;
    display: inline-block;
}

.timestamp-badge {
    font-family: 'Fira Code', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    color: #8B5CF6;
    background: rgba(139, 92, 246, 0.08);
    border: 1px solid rgba(139, 92, 246, 0.35);
    padding: 0.25rem 0.6rem;
    border-radius: 2px;
}

.emotion-pill {
    font-family: 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.2rem 0.55rem;
    border-radius: 2px;
    font-weight: 500;
}

.emotion-pill-joy {
    color: #10B981;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.3);
}

.emotion-pill-neutral {
    color: #9CA3AF;
    background: rgba(156, 163, 175, 0.08);
    border: 1px solid rgba(156, 163, 175, 0.3);
}

.emotion-pill-surprise {
    color: #F59E0B;
    background: rgba(245, 158, 11, 0.08);
    border: 1px solid rgba(245, 158, 11, 0.3);
}

.emotion-pill-sadness {
    color: #3B82F6;
    background: rgba(59, 130, 246, 0.08);
    border: 1px solid rgba(59, 130, 246, 0.3);
}

.emotion-pill-anger {
    color: #EF4444;
    background: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.3);
}

.emotion-pill-fear {
    color: #EC4899;
    background: rgba(236, 72, 153, 0.08);
    border: 1px solid rgba(236, 72, 153, 0.3);
}

.chapter-title {
    font-size: 1.15rem;
    font-weight: 600;
    color: #F7F9FA;
    margin: 0.25rem 0 0.5rem 0;
}

.chapter-text {
    font-size: 0.92rem;
    line-height: 1.55;
    color: #D1D5DB;
    margin-bottom: 0.5rem;
}

/* Metric Bar Container */
.metric-tile {
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(247, 249, 250, 0.12);
    border-radius: 4px;
    padding: 1rem 1.25rem;
}

.metric-label {
    font-family: 'Fira Code', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9CA3AF;
    margin-bottom: 0.3rem;
}

.metric-val {
    font-family: 'Fira Code', monospace;
    font-size: 1.3rem;
    font-weight: 600;
    color: #F7F9FA;
}

/* Custom Button Styling */
button[kind="primary"], div.stButton > button:first-child {
    background-color: #7C3AED !important;
    color: #F7F9FA !important;
    border: 1px solid #8B5CF6 !important;
    border-radius: 3px !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    padding: 0.55rem 1.2rem !important;
    box-shadow: 0 0 12px rgba(124, 58, 237, 0.35) !important;
    transition: all 0.15s ease !important;
}

button[kind="primary"]:hover, div.stButton > button:first-child:hover {
    background-color: #8B5CF6 !important;
    border-color: #A78BFA !important;
    box-shadow: 0 0 18px rgba(139, 92, 246, 0.5) !important;
}

/* Secondary Button Styling */
div.stButton > button[kind="secondary"] {
    background-color: rgba(255, 255, 255, 0.03) !important;
    color: #D1D5DB !important;
    border: 1px solid rgba(247, 249, 250, 0.14) !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    border-radius: 3px !important;
}

/* Expander styling */
[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.015) !important;
    border: 1px solid rgba(247, 249, 250, 0.1) !important;
    border-radius: 4px !important;
    margin-top: 0.75rem !important;
}

[data-testid="stExpander"] summary {
    font-family: 'Fira Code', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #9CA3AF !important;
}

/* TextInput styling */
div[data-testid="stTextInput"] input {
    background-color: rgba(255, 255, 255, 0.03) !important;
    border: 1px solid rgba(247, 249, 250, 0.14) !important;
    color: #F7F9FA !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 3px !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #8B5CF6 !important;
    box-shadow: 0 0 8px rgba(139, 92, 246, 0.3) !important;
}
</style>
"""

st.markdown(TERMINAL_CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# HELPER FUNCTIONS
# -----------------------------------------------------------------------------
def format_timestamp(seconds: float) -> str:
    """Format seconds into MM:SS.SS stamp."""
    mins = int(seconds // 60)
    secs = seconds % 60
    return f"{mins:02d}:{secs:05.2f}"


def get_emotion_pill_html(emotion: str, confidence: float) -> str:
    """Generate HTML for an emotion badge with signal coloring."""
    safe_emotion = emotion.lower()
    conf_pct = f"{confidence * 100:.1f}%"
    pill_class = f"emotion-pill emotion-pill-{safe_emotion}"
    if safe_emotion not in ["joy", "neutral", "surprise", "sadness", "anger", "fear"]:
        pill_class = "emotion-pill emotion-pill-neutral"
    return f'<span class="{pill_class}">{safe_emotion.upper()} • {conf_pct}</span>'


def generate_formatted_txt_notes(payload: Dict[str, Any]) -> str:
    """Generate formatted TXT executive notes for export."""
    meta = payload.get("metadata", {})
    tone = payload.get("tone_summary", {})
    chapters = payload.get("chapters", [])

    lines = [
        "============================================================",
        " SWARAM // PODCAST EXECUTIVE SUMMARY & COGNITION REPORT",
        "============================================================",
        f"File:          {meta.get('file_name', 'N/A')}",
        f"Duration:      {meta.get('duration_seconds', 0)}s",
        f"Sample Rate:   {meta.get('sample_rate', 0)} Hz",
        f"Dominant Tone: {tone.get('dominant_emotion', 'N/A').upper()}",
        f"Tone Conf:     {tone.get('average_confidence', 0)*100:.1f}%",
        "------------------------------------------------------------",
        "\nCHAPTER OUTLINE:",
        "------------------------------------------------------------",
    ]

    for ch in chapters:
        start_stamp = format_timestamp(ch.get("start", 0))
        end_stamp = format_timestamp(ch.get("end", 0))
        lines.append(
            f"[{start_stamp} -> {end_stamp}] Chapter {ch.get('id', '')}: {ch.get('title', '')}"
        )
        lines.append(f"Tone: {ch.get('emotion', 'N/A').upper()} ({ch.get('confidence', 0)*100:.1f}%)")
        lines.append(f"Summary: {ch.get('text', '')}\n")

    lines.append("------------------------------------------------------------")
    lines.append("FULL TRANSCRIPT:")
    lines.append("------------------------------------------------------------")
    for seg in payload.get("transcript", []):
        s_stamp = format_timestamp(seg.get("start", 0))
        e_stamp = format_timestamp(seg.get("end", 0))
        em = seg.get("emotion", "").upper()
        lines.append(f"[{s_stamp} -> {e_stamp}] ({em}) {seg.get('text', '')}")

    return "\n".join(lines)


# -----------------------------------------------------------------------------
# APPLICATION HEADER
# -----------------------------------------------------------------------------
st.markdown(
    """<div class="hero-container">
<div class="hero-title"><span class="signal-dot"></span>SWARAM // AI AUDIO COGNITION</div>
<div class="hero-sub">TIMESTAMPED TRANSCRIPTION • EMOTIONAL TONE ANALYSIS • SEMANTIC CHAPTERING</div>
</div>""",
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# SESSION STATE INITIALIZATION
# -----------------------------------------------------------------------------
if "active_audio_path" not in st.session_state:
    st.session_state.active_audio_path = None
if "active_audio_name" not in st.session_state:
    st.session_state.active_audio_name = None
if "pipeline_results" not in st.session_state:
    st.session_state.pipeline_results = None


# Warm/register cached models
get_cached_whisper()
get_cached_emotion()
get_cached_embeddings()
get_cached_titling()


# -----------------------------------------------------------------------------
# INPUT STAGE & CONTROLS
# -----------------------------------------------------------------------------
col_input, col_sample = st.columns([3, 1], gap="medium")

with col_input:
    uploaded_file = st.file_uploader(
        "UPLOAD AUDIO FILE (.WAV, .MP3, .M4A)",
        type=["wav", "mp3", "m4a", "ogg", "flac"],
        help="Upload podcast or voice audio for complete analysis.",
    )

with col_sample:
    st.markdown('<div style="height: 28px;"></div>', unsafe_allow_html=True)
    if st.button("LOAD SAMPLE PODCAST", use_container_width=True):
        sample_file_path = os.path.join("data", "samples", "sample.wav")
        if os.path.exists(sample_file_path):
            st.session_state.active_audio_path = sample_file_path
            st.session_state.active_audio_name = "sample.wav"
            st.session_state.pipeline_results = None
            st.rerun()
        else:
            st.warning("Sample audio file data/samples/sample.wav not found on disk.")

# Handle uploaded file stream
if uploaded_file is not None:
    if uploaded_file.size == 0:
        st.error("Uploaded file is empty (0 bytes). Please upload a valid audio recording.")
    else:
        temp_dir = tempfile.gettempdir()
        saved_upload_path = os.path.join(temp_dir, f"swaram_upload_{uploaded_file.name}")
        with open(saved_upload_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if (
            st.session_state.active_audio_path != saved_upload_path
            or st.session_state.active_audio_name != uploaded_file.name
        ):
            st.session_state.active_audio_path = saved_upload_path
            st.session_state.active_audio_name = uploaded_file.name
            st.session_state.pipeline_results = None

# Audio Playback Strip & Analysis Action
if st.session_state.active_audio_path and os.path.exists(st.session_state.active_audio_path):
    st.markdown(
        f'<div class="mono-stamp" style="margin: 0.5rem 0;">LOADED SOURCE // {st.session_state.active_audio_name.upper()}</div>',
        unsafe_allow_html=True,
    )
    st.audio(st.session_state.active_audio_path)

    trigger_col, _ = st.columns([2, 4])
    with trigger_col:
        analyze_clicked = st.button("ANALYZE AUDIO STREAM", type="primary", use_container_width=True)

    if analyze_clicked:
        with st.spinner("EXECUTING NEURAL COGNITION PIPELINE [TRANSCRIBE • EMOTIONS • CHAPTERS • TITLING]..."):
            try:
                results = process_audio(
                    st.session_state.active_audio_path,
                    use_cache=True,
                )
                st.session_state.pipeline_results = results
            except FileNotFoundError:
                st.error("The specified audio file could not be found.")
            except ValueError as ve:
                st.error(f"Format error: {str(ve)}")
            except Exception as e:
                st.error(f"Error during audio processing: {str(e)}")

# -----------------------------------------------------------------------------
# RESULTS DISPLAY
# -----------------------------------------------------------------------------
if st.session_state.pipeline_results:
    data = st.session_state.pipeline_results
    metadata = data.get("metadata", {})
    chapters = data.get("chapters", [])
    transcript = data.get("transcript", [])
    tone = data.get("tone_summary", {})

    st.markdown("<hr style='border-color: rgba(247, 249, 250, 0.12); margin: 2rem 0;'>", unsafe_allow_html=True)

    # 1. TECHNICAL METADATA BAR
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">STREAM TELEMETRY</div>', unsafe_allow_html=True)
    m1, m2, m3, m4, m5 = st.columns(5)
    with m1:
        st.markdown(
            f'<div class="metric-tile"><div class="metric-label">DURATION</div><div class="metric-val">{metadata.get("duration_seconds", 0)}s</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-tile"><div class="metric-label">SAMPLE RATE</div><div class="metric-val">{metadata.get("sample_rate", 0)} HZ</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-tile"><div class="metric-label">CHANNELS</div><div class="metric-val">{metadata.get("channels", 1)} (MONO)</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f'<div class="metric-tile"><div class="metric-label">DOMINANT TONE</div><div class="metric-val" style="color: #8B5CF6;">{tone.get("dominant_emotion", "NEUTRAL").upper()}</div></div>',
            unsafe_allow_html=True,
        )
    with m5:
        st.markdown(
            f'<div class="metric-tile"><div class="metric-label">AVG CONFIDENCE</div><div class="metric-val">{tone.get("average_confidence", 0)*100:.1f}%</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

    # 2. CHAPTER TIMELINE FEED & TRANSCRIPT DRAWER
    left_feed, right_side = st.columns([5, 3], gap="large")

    with left_feed:
        st.markdown(
            f'<div class="hero-sub" style="margin-bottom: 0.75rem;">SEMANTIC CHAPTER TIMELINE ({len(chapters)} CHAPTERS IDENTIFIED)</div>',
            unsafe_allow_html=True,
        )

        for ch in chapters:
            start_str = format_timestamp(ch.get("start", 0))
            end_str = format_timestamp(ch.get("end", 0))
            ch_emotion = ch.get("emotion", "neutral")
            ch_conf = ch.get("confidence", 0.0)
            pill_html = get_emotion_pill_html(ch_emotion, ch_conf)

            card_html = (
                '<div class="terminal-card">'
                '<div class="card-header-bar">'
                f'<span class="timestamp-badge">[ {start_str} → {end_str} ]</span>'
                f'{pill_html}'
                '</div>'
                f'<div class="chapter-title">{ch.get("title", "Untitled Chapter")}</div>'
                f'<div class="chapter-text">{ch.get("text", "")}</div>'
                '</div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

            # Collapsible segment-by-segment drawer
            ch_segments = ch.get("segments", [])
            if ch_segments:
                with st.expander(f"EXPAND CHAPTER {ch.get('id', '')} SEGMENTS ({len(ch_segments)} LINES)"):
                    for seg in ch_segments:
                        seg_s = format_timestamp(seg.get("start", 0))
                        seg_e = format_timestamp(seg.get("end", 0))
                        seg_em = seg.get("emotion", "neutral").upper()
                        seg_cf = f"{float(seg.get('confidence', 0))*100:.1f}%"
                        seg_row_html = (
                            '<div style="padding: 0.35rem 0; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.85rem;">'
                            f'<span class="mono-stamp" style="margin-right: 0.4rem;">{seg_s} → {seg_e}</span>'
                            f'<span class="mono-stamp" style="margin-right: 0.4rem; color: #8B5CF6;">{seg_em} ({seg_cf})</span>'
                            f'<span style="color: #E5E7EB;">{seg.get("text", "")}</span>'
                            '</div>'
                        )
                        st.markdown(seg_row_html, unsafe_allow_html=True)

    with right_side:
        # Search & Full Transcript Filtering
        st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">TRANSCRIPT SEARCH & FILTER</div>', unsafe_allow_html=True)
        search_query = st.text_input(
            "FILTER TRANSCRIPT",
            placeholder="Search keywords or timestamps...",
            label_visibility="collapsed",
        )

        filtered_segments = transcript
        if search_query:
            q = search_query.strip().lower()
            filtered_segments = [
                s for s in transcript
                if q in s.get("text", "").lower()
                or q in s.get("emotion", "").lower()
                or q in format_timestamp(s.get("start", 0))
            ]

        st.markdown(
            f'<div class="mono-stamp" style="margin-bottom: 0.75rem;">SHOWING {len(filtered_segments)} / {len(transcript)} SEGMENTS</div>',
            unsafe_allow_html=True,
        )

        # Assemble clean, non-indented HTML string for the transcript scrollbox
        box_items = []
        if not filtered_segments:
            box_items.append('<div style="color: #9CA3AF; font-size: 0.85rem; font-family: monospace;">NO MATCHING SEGMENTS FOUND</div>')
        else:
            for s in filtered_segments:
                st_time = format_timestamp(s.get("start", 0))
                em_tag = s.get("emotion", "neutral").upper()
                item_html = (
                    '<div style="margin-bottom: 0.65rem; padding-bottom: 0.65rem; border-bottom: 1px solid rgba(255,255,255,0.04);">'
                    '<div style="display: flex; gap: 0.4rem; margin-bottom: 0.2rem;">'
                    f'<span class="mono-stamp" style="font-size: 0.68rem;">{st_time}</span>'
                    f'<span class="mono-stamp" style="font-size: 0.68rem; color: #8B5CF6;">{em_tag}</span>'
                    '</div>'
                    f'<div style="color: #D1D5DB; font-size: 0.88rem; line-height: 1.45;">{s.get("text", "")}</div>'
                    '</div>'
                )
                box_items.append(item_html)

        inner_content = "".join(box_items)
        transcript_box_html = (
            '<div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(247,249,250,0.12); '
            'border-radius: 4px; padding: 1rem; max-height: 480px; overflow-y: auto;">'
            f'{inner_content}'
            '</div>'
        )
        st.markdown(transcript_box_html, unsafe_allow_html=True)

        st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

        # 3. EXPORT ACTIONS
        st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">COGNITION EXPORT</div>', unsafe_allow_html=True)
        exp_col1, exp_col2 = st.columns(2)
        with exp_col1:
            json_str = json.dumps(data, indent=2)
            st.download_button(
                label="DOWNLOAD JSON",
                data=json_str,
                file_name=f"swaram_{os.path.splitext(st.session_state.active_audio_name)[0]}.json",
                mime="application/json",
                use_container_width=True,
            )
        with exp_col2:
            txt_notes = generate_formatted_txt_notes(data)
            st.download_button(
                label="DOWNLOAD NOTES",
                data=txt_notes,
                file_name=f"swaram_{os.path.splitext(st.session_state.active_audio_name)[0]}_notes.txt",
                mime="text/plain",
                use_container_width=True,
            )
