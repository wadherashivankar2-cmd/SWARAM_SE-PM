"""
SWARAM // Visual Emotion Arc & Signal Inflection Radar Module.
Renders interactive color-coded timeline strips, telemetry bars, and affective insight cards.
"""

import json
import os
from typing import Any, Dict, List, Optional
import streamlit as st
from src.ui.theme import (
    format_timestamp,
    generate_formatted_txt_notes,
    get_emotion_pill_html,
)

EMOTION_COLORS = {
    "joy": "#10B981",       # Emerald
    "surprise": "#F59E0B",  # Amber
    "neutral": "#6B7280",   # Neutral Slate
    "sadness": "#3B82F6",   # Electric Blue
    "anger": "#EF4444",     # Vivid Red
    "fear": "#EC4899",      # Pink
    "disgust": "#8B5CF6",   # Violet
}


def detect_inflections(segments: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Detect cognitive signal inflections and affective peaks from transcript segments.

    Identifies:
    1. Sharp Tone Shifts (e.g., transition from NEUTRAL to SURPRISE/JOY/ANGER).
    2. High-Confidence Affective Peaks (peak emotional intensity).
    3. Sentiment Reversals (e.g., JOY to SADNESS/ANGER).

    Returns:
        List of inflection dictionaries sorted by prominence.
    """
    if not segments:
        return []

    candidates: List[Dict[str, Any]] = []

    for i, seg in enumerate(segments):
        emotion = str(seg.get("emotion", "neutral")).lower()
        confidence = float(seg.get("confidence", 0.0))
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", 0.0))
        text = str(seg.get("text", "")).strip()

        if not text:
            continue

        prev_em = str(segments[i - 1].get("emotion", "neutral")).lower() if i > 0 else "neutral"

        # 1. Multimodal Vocal-Lexical Dissonance Subtext Alerts
        diss = str(seg.get("dissonance_type", "ALIGNED"))
        if diss == "VOCAL_SURGE":
            candidates.append({
                "type": "VOCAL SURGE // HIGH PROSODIC EMPHASIS ON NEUTRAL WORDS",
                "tag": "⚡ SUBTEXT ALERT",
                "emotion": emotion,
                "confidence": confidence,
                "start": start,
                "end": end,
                "text": text,
                "score": 1.75,
            })
        elif diss == "DEADPAN_SUBTEXT":
            candidates.append({
                "type": "DEADPAN SUBTEXT // FLAT PROSODY CONTRADICTS POSITIVE LEXICON",
                "tag": "🎭 SUBTEXT ALERT",
                "emotion": emotion,
                "confidence": confidence,
                "start": start,
                "end": end,
                "text": text,
                "score": 1.80,
            })
        # 2. Neutral to Affective Breakout
        elif prev_em == "neutral" and emotion != "neutral" and confidence >= 0.5:
            candidates.append({
                "type": f"TONE SHIFT // NEUTRAL ➔ {emotion.upper()}",
                "tag": "⚡ INFLECTION",
                "emotion": emotion,
                "confidence": confidence,
                "start": start,
                "end": end,
                "text": text,
                "score": confidence * 1.5,
            })
        # 2. Polarity Reversal (Positive <-> Negative)
        elif (prev_em in ["joy", "surprise"] and emotion in ["sadness", "anger", "fear"]) or (
            prev_em in ["sadness", "anger", "fear"] and emotion in ["joy", "surprise"]
        ):
            candidates.append({
                "type": f"POLARITY SHIFT // {prev_em.upper()} ➔ {emotion.upper()}",
                "tag": "🌊 DIVERGENCE",
                "emotion": emotion,
                "confidence": confidence,
                "start": start,
                "end": end,
                "text": text,
                "score": confidence * 1.6,
            })
        # 3. High-Confidence Affective Peak
        elif emotion != "neutral" and confidence >= 0.65:
            candidates.append({
                "type": f"AFFECTIVE PEAK // {emotion.upper()}",
                "tag": "🎯 SIGNAL PEAK",
                "emotion": emotion,
                "confidence": confidence,
                "start": start,
                "end": end,
                "text": text,
                "score": confidence * 1.3,
            })

    # Deduplicate candidates within 3 seconds of each other
    candidates.sort(key=lambda x: x["score"], reverse=True)
    deduped: List[Dict[str, Any]] = []
    used_starts: List[float] = []

    for c in candidates:
        if not any(abs(c["start"] - s) < 3.0 for s in used_starts):
            deduped.append(c)
            used_starts.append(c["start"])
            if len(deduped) >= top_k:
                break

    # If no sharp shifts found, fallback to highest confidence segments
    if not deduped:
        sorted_segs = sorted(segments, key=lambda s: float(s.get("confidence", 0)), reverse=True)
        for s in sorted_segs[:top_k]:
            deduped.append({
                "type": f"DOMINANT SIGNAL // {s.get('emotion', 'NEUTRAL').upper()}",
                "tag": "🎙️ FOCAL POINT",
                "emotion": s.get("emotion", "neutral"),
                "confidence": float(s.get("confidence", 0.5)),
                "start": float(s.get("start", 0)),
                "end": float(s.get("end", 0)),
                "text": s.get("text", ""),
                "score": 1.0,
            })

    return deduped


def render_telemetry_bar(payload: Dict[str, Any]) -> None:
    """Render the stream telemetry metric tiles."""
    metadata = payload.get("metadata", {})
    tone = payload.get("tone_summary", {})
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">STREAM TELEMETRY</div>', unsafe_allow_html=True)
    m1, m2, m3, m4, m5 = st.columns(5)
    metrics = [
        ("DURATION", f"{metadata.get('duration_seconds', 0)}s", ""),
        ("SAMPLE RATE", f"{metadata.get('sample_rate', 0)} HZ", ""),
        ("ENGINE PRECISION", f"{metadata.get('model_size', 'base').upper()}", "color: #A5B4FC;"),
        ("DOMINANT TONE", f"{tone.get('dominant_emotion', 'NEUTRAL').upper()}", "color: #818CF8;"),
        ("AVG CONFIDENCE", f"{tone.get('average_confidence', 0)*100:.1f}%", ""),
    ]
    for col, (lbl, val, style) in zip([m1, m2, m3, m4, m5], metrics):
        with col:
            st.markdown(
                f'<div class="metric-tile telemetry-card"><div class="metric-label">{lbl}</div><div class="metric-val" style="{style}">{val}</div></div>',
                unsafe_allow_html=True,
            )
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)


def render_system_profiler(payload: Dict[str, Any]) -> None:
    """
    Render live SE-PM engineering telemetry and latency profiler expander.
    Displays stage breakdowns (ASR, Prosody, NLP, Summary), Real-Time Factor (RTF),
    and Cache status.
    """
    telemetry = payload.get("telemetry", {})
    if not telemetry:
        return

    cache_status = telemetry.get("cache_status", "COLD_INFERENCE")
    is_hit = (cache_status == "SHA256_CACHE_HIT")
    cache_color = "#10B981" if is_hit else "#818CF8"

    expander_title = f"[ SE-PM SYSTEM TELEMETRY // NFR PROFILER ] — RTF: {telemetry.get('real_time_factor', 0.0):.3f}x • {cache_status}"
    with st.expander(expander_title, expanded=False):
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.markdown(
                f'<div class="metric-tile telemetry-card">'
                f'<div class="metric-label">WHISPER ASR</div>'
                f'<div class="metric-val" style="color: #A5B4FC;">{telemetry.get("asr_ms", 0.0):.1f} ms</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                f'<div class="metric-tile telemetry-card">'
                f'<div class="metric-label">PROSODY & FUSION</div>'
                f'<div class="metric-val">{telemetry.get("prosody_ms", 0.0):.1f} ms</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                f'<div class="metric-tile telemetry-card">'
                f'<div class="metric-label">NLP & CLUSTERING</div>'
                f'<div class="metric-val">{telemetry.get("nlp_ms", 0.0):.1f} ms</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with c4:
            st.markdown(
                f'<div class="metric-tile telemetry-card">'
                f'<div class="metric-label">FLAN-T5 SYNTHESIS</div>'
                f'<div class="metric-val">{telemetry.get("summary_ms", 0.0):.1f} ms</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with c5:
            st.markdown(
                f'<div class="metric-tile telemetry-card">'
                f'<div class="metric-label">TOTAL LATENCY</div>'
                f'<div class="metric-val" style="color: {cache_color};">{telemetry.get("total_ms", 0.0):.1f} ms</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        retrieval_text = f" • Retrieval: {telemetry.get('retrieval_ms', 0.0):.1f} ms" if is_hit else ""
        st.markdown(
            f'<div style="margin-top: 0.65rem; padding: 0.5rem 0.85rem; background: rgba(255,255,255,0.03); border-radius: 6px; border: 1px solid rgba(255,255,255,0.06); display: flex; justify-content: space-between; align-items: center; font-family: \'SF Mono\', monospace; font-size: 0.72rem; color: #9CA3AF;">'
            f'<div><span style="color: #D1D5DB; font-weight: 600;">STACK:</span> {telemetry.get("architecture_stack", "SWARAM Multi-Engine")}</div>'
            f'<div><span style="color: {cache_color}; font-weight: 600;">STATUS:</span> {cache_status}{retrieval_text} | <span style="color: #A5B4FC; font-weight: 600;">RTF:</span> {telemetry.get("real_time_factor", 0.0):.3f}x</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)


def render_speech_dynamics(payload: Dict[str, Any]) -> None:
    """Render acoustic pacing, speech coach dynamics, and vocal density telemetry."""
    pacing = payload.get("pacing", {})
    if not pacing:
        return

    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">ACOUSTIC PACING // SPEECH DYNAMICS STRIP</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)

    pacing_lbl = pacing.get("pacing_label", "OPTIMAL")
    if pacing_lbl == "OPTIMAL":
        pacing_color = "color: #10B981;"
    elif pacing_lbl == "DELIBERATE":
        pacing_color = "color: #F59E0B;"
    else:
        pacing_color = "color: #EF4444;"

    metrics = [
        ("CADENCE", f"{pacing.get('overall_wpm', 0.0)} WPM", "color: #A5B4FC;"),
        ("PACING TIER", pacing_lbl, pacing_color),
        ("SPEECH DENSITY", f"{pacing.get('speech_density_pct', 0.0)}%", ""),
        ("SPOKEN FILLERS", f"{pacing.get('filler_count', 0)} DETECTED", "color: #FBBF24;" if pacing.get('filler_count', 0) > 0 else ""),
        ("WORD VOLUME", f"{pacing.get('total_words', 0)} WORDS", ""),
    ]

    for col, (lbl, val, style) in zip([c1, c2, c3, c4, c5], metrics):
        with col:
            st.markdown(
                f'<div class="metric-tile telemetry-card"><div class="metric-label">{lbl}</div><div class="metric-val" style="{style}">{val}</div></div>',
                unsafe_allow_html=True,
            )
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)


def render_emotional_trajectory(payload: Dict[str, Any]) -> None:
    """
    Render an interactive, color-coded timeline strip across the audio duration.
    Hovering shows timestamps and affective classification; clicking seeks the audio deck.
    """
    segments = payload.get("transcript", [])
    meta = payload.get("metadata", {})
    duration = float(meta.get("duration_seconds", 0.0))

    if not segments or duration <= 0:
        return

    st.markdown('<div class="hero-sub" style="margin-bottom: 0.65rem;">EMOTIONAL TRAJECTORY STRIP // TIME-AFFECTIVE ARC</div>', unsafe_allow_html=True)

    slices_html: List[str] = []
    for seg in segments:
        s_start = float(seg.get("start", 0.0))
        s_end = float(seg.get("end", 0.0))
        em = str(seg.get("emotion", "neutral")).lower()
        conf = float(seg.get("confidence", 0.0))
        color = EMOTION_COLORS.get(em, "#6B7280")

        left_pct = (s_start / duration) * 100
        width_pct = max(0.6, ((s_end - s_start) / duration) * 100)
        start_str = format_timestamp(s_start)
        end_str = format_timestamp(s_end)
        snippet = seg.get("text", "").replace('"', "&quot;")[:60]

        slice_el = (
            f'<div class="trajectory-slice" '
            f'style="left: {left_pct:.2f}%; width: {width_pct:.2f}%; background-color: {color};" '
            f'title="[{start_str} - {end_str}] {em.upper()} ({conf*100:.1f}%) : &quot;{snippet}...&quot;" '
            f'onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({s_start});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({s_start});}}">'
            f'</div>'
        )
        slices_html.append(slice_el)

    container_html = f"""
    <style>
    .trajectory-container {{
        width: 100%;
        background: rgba(15, 15, 20, 0.78);
        border: 1px solid rgba(99, 102, 241, 0.32);
        border-radius: 8px;
        padding: 0.85rem 1.15rem;
        margin-bottom: 1.5rem;
        backdrop-filter: blur(10px);
    }}
    .trajectory-bar {{
        position: relative;
        width: 100%;
        height: 22px;
        background: rgba(255, 255, 255, 0.04);
        border-radius: 6px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.08);
        cursor: pointer;
    }}
    .trajectory-slice {{
        position: absolute;
        top: 0;
        height: 100%;
        opacity: 0.82;
        transition: opacity 0.15s ease, transform 0.15s ease, filter 0.15s ease;
    }}
    .trajectory-slice:hover {{
        opacity: 1;
        filter: brightness(1.25);
        transform: scaleY(1.15);
        z-index: 10;
    }}
    .trajectory-ruler {{
        display: flex;
        justify-content: space-between;
        margin-top: 0.35rem;
        font-family: 'SF Mono', 'Fira Code', monospace;
        font-size: 0.68rem;
        color: #9CA3AF;
        letter-spacing: 0.08em;
    }}
    .trajectory-legend {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.75rem;
        margin-top: 0.65rem;
        align-items: center;
    }}
    .legend-item {{
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        font-family: 'SF Mono', 'Fira Code', monospace;
        font-size: 0.68rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #D1D5DB;
    }}
    .legend-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }}
    </style>

    <div class="trajectory-container">
        <div class="trajectory-bar">
            {"".join(slices_html)}
        </div>
        <div class="trajectory-ruler">
            <span>00:00.00</span>
            <span>{format_timestamp(duration * 0.25)}</span>
            <span>{format_timestamp(duration * 0.5)}</span>
            <span>{format_timestamp(duration * 0.75)}</span>
            <span>{format_timestamp(duration)}</span>
        </div>
        <div class="trajectory-legend">
            <span class="legend-item"><span class="legend-dot" style="background: #10B981;"></span> JOY</span>
            <span class="legend-item"><span class="legend-dot" style="background: #F59E0B;"></span> SURPRISE</span>
            <span class="legend-item"><span class="legend-dot" style="background: #6B7280;"></span> NEUTRAL</span>
            <span class="legend-item"><span class="legend-dot" style="background: #3B82F6;"></span> SADNESS</span>
            <span class="legend-item"><span class="legend-dot" style="background: #EF4444;"></span> ANGER</span>
            <span class="legend-item"><span class="legend-dot" style="background: #EC4899;"></span> FEAR</span>
            <span class="legend-item"><span class="legend-dot" style="background: #8B5CF6;"></span> DISGUST</span>
            <span style="margin-left: auto; font-family: monospace; font-size: 0.68rem; color: #818CF8;">TAP BAR TO JUMP PLAYHEAD</span>
        </div>
    </div>
    """
    st.markdown(container_html, unsafe_allow_html=True)


def render_inflection_radar(payload: Dict[str, Any]) -> None:
    """
    Render cognitive inflection cards highlighting top emotional peaks and shifts.
    Each card provides a one-click button to jump audio playback to that signal moment.
    """
    segments = payload.get("transcript", [])
    inflections = detect_inflections(segments, top_k=3)

    if not inflections:
        return

    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">COGNITIVE INFLECTION RADAR // CRITICAL AFFECTIVE SIGNALS</div>', unsafe_allow_html=True)

    cols = st.columns(len(inflections))
    for idx, (col, item) in enumerate(zip(cols, inflections)):
        start_str = format_timestamp(item["start"])
        pill_html = get_emotion_pill_html(item["emotion"], item["confidence"])
        quote = item["text"]
        if len(quote) > 130:
            quote = quote[:127] + "..."

        card_html = (
            f'<div class="inflection-card" style="padding: 1.1rem; height: 100%; display: flex; flex-direction: column; justify-content: space-between;">'
            f'<div>'
            f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">'
            f'<span class="mono-stamp" style="color: #A5B4FC; border-color: rgba(99,102,241,0.35); font-weight: 600;">{item["tag"]}</span>'
            f'{pill_html}'
            f'</div>'
            f'<div style="font-family: \'SF Mono\', monospace; font-size: 0.74rem; font-weight: 600; color: #E0E7FF; margin-bottom: 0.4rem;">{item["type"]}</div>'
            f'<div style="font-size: 0.84rem; line-height: 1.45; color: #D1D5DB; margin-bottom: 0.85rem; font-style: italic;">&ldquo;{quote}&rdquo;</div>'
            f'</div>'
            f'<div style="display: flex; justify-content: space-between; align-items: center; padding-top: 0.5rem; border-top: 1px solid rgba(255,255,255,0.06);">'
            f'<span class="timestamp-badge">[ {start_str} ]</span>'
            f'<button class="play-chapter-btn" onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({item["start"]});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({item["start"]});}}">'
            f'▶ JUMP TO SIGNAL'
            f'</button>'
            f'</div>'
            f'</div>'
        )
        with col:
            st.markdown(card_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)


def render_executive_brief(payload: Dict[str, Any]) -> None:
    """
    Render FLAN-T5 synthesized executive brief bullets and standout affective pull-quotes.
    """
    brief_data = payload.get("executive_brief", {})
    bullets = brief_data.get("summary_bullets", [])
    quotes = brief_data.get("pull_quotes", [])

    if not bullets and not quotes:
        return

    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">FLAN-T5 EXECUTIVE BRIEF & PULL-QUOTE HIGHLIGHTS</div>', unsafe_allow_html=True)

    # 1. 3-Point Executive Takeaway Box
    if bullets:
        bullet_items = "".join(
            f'<div style="display: flex; align-items: flex-start; gap: 0.75rem; margin-bottom: 0.65rem;">'
            f'<span class="mono-stamp" style="color: #6366F1; border-color: rgba(99,102,241,0.4); font-weight: 700;">● 0{i+1}</span>'
            f'<span style="font-size: 0.9rem; line-height: 1.5; color: #E5E7EB;">{bullet}</span>'
            f'</div>'
            for i, bullet in enumerate(bullets[:3])
        )
        st.markdown(
            f'<div class="terminal-card" style="padding: 1.15rem 1.35rem; margin-bottom: 1.25rem;">'
            f'<div style="font-family: \'SF Mono\', monospace; font-size: 0.72rem; letter-spacing: 0.12em; color: #A5B4FC; margin-bottom: 0.75rem; text-transform: uppercase;">SYNTHESIZED COGNITIVE TAKEAWAYS</div>'
            f'{bullet_items}'
            f'</div>',
            unsafe_allow_html=True,
        )

    # 2. Standout Pull-Quote Highlights
    if quotes:
        q_cols = st.columns(len(quotes))
        for col, q in zip(q_cols, quotes):
            start_str = format_timestamp(q["start"])
            end_str = format_timestamp(q["end"])
            pill_html = get_emotion_pill_html(q["emotion"], q["confidence"])
            vocal_tag = ""
            if q.get("emphasis_alert"):
                vocal_tag = '<span class="mono-stamp" style="border-color: rgba(239, 68, 68, 0.5); color: #FCA5A5; background: rgba(239, 68, 68, 0.12); margin-right: 0.3rem;">⚡ EMPHASIS</span>'
            elif q.get("vocal_intensity") == "HIGH_ENERGY":
                vocal_tag = '<span class="mono-stamp" style="color: #F59E0B; border-color: rgba(245, 158, 11, 0.35); margin-right: 0.3rem;">🔥 HIGH ENERGY</span>'

            card_html = (
                f'<div class="inflection-card" style="padding: 1.1rem; height: 100%; display: flex; flex-direction: column; justify-content: space-between;">'
                f'<div>'
                f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.6rem;">'
                f'<span class="mono-stamp" style="color: #818CF8; border-color: rgba(99,102,241,0.35);">🎙️ PULL QUOTE</span>'
                f'<div style="display: flex; align-items: center;">{vocal_tag}{pill_html}</div>'
                f'</div>'
                f'<div style="font-size: 0.88rem; line-height: 1.5; color: #F3F4F6; margin-bottom: 0.95rem; font-style: italic;">&ldquo;{q["text"]}&rdquo;</div>'
                f'</div>'
                f'<div style="display: flex; justify-content: space-between; align-items: center; padding-top: 0.55rem; border-top: 1px solid rgba(255,255,255,0.06);">'
                f'<span class="timestamp-badge">[ {start_str} → {end_str} ]</span>'
                f'<button class="play-chapter-btn" onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({q["start"]});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({q["start"]});}}">'
                f'▶ PLAY QUOTE'
                f'</button>'
                f'</div>'
                f'</div>'
            )
            with col:
                st.markdown(card_html, unsafe_allow_html=True)
        st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)


def render_chapter_timeline(chapters: List[Dict[str, Any]]) -> None:
    """Render the semantic chapter feed with interactive jump buttons and collapsible segments."""
    st.markdown(
        f'<div class="hero-sub" style="margin-bottom: 0.75rem;">SEMANTIC CHAPTER TIMELINE ({len(chapters)} CHAPTERS IDENTIFIED)</div>',
        unsafe_allow_html=True,
    )
    for ch in chapters:
        s_str = format_timestamp(ch.get("start", 0))
        e_str = format_timestamp(ch.get("end", 0))
        s_sec = ch.get("start", 0)
        pill = get_emotion_pill_html(ch.get("emotion", "neutral"), ch.get("confidence", 0.0))
        wpm_tag = f'<span class="mono-stamp" style="color: #A5B4FC; font-size: 0.68rem;">{ch["wpm"]} WPM</span>' if ch.get("wpm") else ""
        has_subtext = any(s.get("dissonance_type") in ("VOCAL_SURGE", "DEADPAN_SUBTEXT") for s in ch.get("segments", []))
        subtext_tag = '<span class="mono-stamp" style="color: #F472B6; border-color: rgba(236,72,153,0.45); font-size: 0.68rem;">⚡ SUBTEXT ALERT</span>' if has_subtext else ""

        card_html = (
            f'<div class="terminal-card chapter-card">'
            f'<div class="card-header-bar">'
            f'<span class="timestamp-badge">[ {s_str} → {e_str} ]</span>'
            f'<div style="display:flex; align-items:center; gap:0.5rem;">{subtext_tag}{wpm_tag}{pill}'
            f'<button class="play-chapter-btn" onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({s_sec});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({s_sec});}}">▶ PLAY CHAPTER</button></div>'
            f'</div>'
            f'<div class="chapter-title">{ch.get("title", "Untitled Chapter")}</div>'
            f'<div class="chapter-text">{ch.get("text", "")}</div>'
            f'</div>'
        )
        st.markdown(card_html, unsafe_allow_html=True)

        ch_segs = ch.get("segments", [])
        if ch_segs:
            with st.expander(f"EXPAND CHAPTER {ch.get('id', '')} SEGMENTS ({len(ch_segs)} LINES)"):
                for seg in ch_segs:
                    ss = format_timestamp(seg.get("start", 0))
                    ee = format_timestamp(seg.get("end", 0))
                    s_start = seg.get("start", 0)
                    em = seg.get("emotion", "neutral").upper()
                    cf = f"{float(seg.get('confidence', 0))*100:.1f}%"
                    vocal_tag = ""
                    if seg.get("emphasis_alert"):
                        vocal_tag = '<span class="mono-stamp" style="margin-right: 0.4rem; border-color: rgba(239, 68, 68, 0.5); color: #FCA5A5; background: rgba(239, 68, 68, 0.12);">⚡ EMPHASIS</span>'
                    elif seg.get("vocal_intensity") == "HIGH_ENERGY":
                        vocal_tag = '<span class="mono-stamp" style="margin-right: 0.4rem; color: #F59E0B; border-color: rgba(245, 158, 11, 0.35);">🔥 HIGH ENERGY</span>'

                    diss = seg.get("dissonance_type", "ALIGNED")
                    diss_tag = ""
                    if diss == "VOCAL_SURGE":
                        diss_tag = '<span class="mono-stamp" style="margin-right: 0.4rem; border-color: rgba(245, 158, 11, 0.5); color: #FCD34D; background: rgba(245, 158, 11, 0.14);">⚡ VOCAL SURGE</span>'
                    elif diss == "DEADPAN_SUBTEXT":
                        diss_tag = '<span class="mono-stamp" style="margin-right: 0.4rem; border-color: rgba(236, 72, 153, 0.5); color: #F472B6; background: rgba(236, 72, 153, 0.14);">🎭 DEADPAN SUBTEXT</span>'

                    st.markdown(
                        f'<div style="padding: 0.35rem 0; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.85rem; display: flex; align-items: center; justify-content: space-between;">'
                        f'<div><span class="mono-stamp" style="margin-right: 0.4rem;">{ss} → {ee}</span>'
                        f'<span class="mono-stamp" style="margin-right: 0.4rem; color: #818CF8;">{em} ({cf})</span>'
                        f'{vocal_tag}'
                        f'{diss_tag}'
                        f'<span style="color: #E5E7EB;">{seg.get("text", "")}</span></div>'
                        f'<button class="play-chapter-btn" style="padding: 0.15rem 0.45rem; font-size: 0.65rem;" onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({s_start});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({s_start});}}">▶ JUMP</button>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )


def render_transcript_search(transcript: List[Dict[str, Any]]) -> None:
    """Render transcript keyword search with interactive timestamp jump buttons."""
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">TRANSCRIPT SEARCH & FILTER</div>', unsafe_allow_html=True)
    search_query = st.text_input("FILTER TRANSCRIPT", placeholder="Search keywords or timestamps...", label_visibility="collapsed")
    filtered = [
        s for s in transcript
        if not search_query
        or search_query.strip().lower() in f"{s.get('text', '')} {s.get('emotion', '')} {format_timestamp(s.get('start', 0))}".lower()
    ]

    st.markdown(f'<div class="mono-stamp" style="margin-bottom: 0.75rem;">SHOWING {len(filtered)} / {len(transcript)} SEGMENTS</div>', unsafe_allow_html=True)
    box_items: List[str] = []
    if filtered:
        for s in filtered:
            diss = s.get("dissonance_type", "ALIGNED")
            if diss == "VOCAL_SURGE":
                diss_badge = '<span class="mono-stamp" style="font-size: 0.68rem; color: #FCD34D; border-color: rgba(245, 158, 11, 0.4);">⚡ VOCAL SURGE</span>'
            elif diss == "DEADPAN_SUBTEXT":
                diss_badge = '<span class="mono-stamp" style="font-size: 0.68rem; color: #F472B6; border-color: rgba(236, 72, 153, 0.4);">🎭 DEADPAN SUBTEXT</span>'
            else:
                diss_badge = ""

            s_start = float(s.get("start", 0.0))
            ts_str = format_timestamp(s_start)
            em_str = str(s.get("emotion", "neutral")).upper()

            item_html = (
                f'<div style="margin-bottom: 0.65rem; padding-bottom: 0.65rem; border-bottom: 1px solid rgba(255,255,255,0.04);">'
                f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.2rem;">'
                f'<div style="display:flex; gap:0.4rem; align-items:center;">'
                f'<span class="mono-stamp" style="font-size: 0.68rem;">{ts_str}</span>'
                f'<span class="mono-stamp" style="font-size: 0.68rem; color: #818CF8;">{em_str}</span>'
                f'{diss_badge}'
                f'</div>'
                f'<button class="play-chapter-btn" style="padding: 0.15rem 0.45rem; font-size: 0.65rem;" onclick="if(window.parent.__SWARAM_SEEK__){{window.parent.__SWARAM_SEEK__({s_start});}}else if(window.__SWARAM_SEEK__){{window.__SWARAM_SEEK__({s_start});}}">▶ JUMP</button>'
                f'</div>'
                f'<div style="color: #D1D5DB; font-size: 0.88rem; line-height: 1.45;">{s.get("text", "")}</div>'
                f'</div>'
            )
            box_items.append(item_html)
    else:
        box_items = ['<div style="color: #9CA3AF; font-size: 0.85rem; font-family: monospace;">NO MATCHING SEGMENTS FOUND</div>']

    st.markdown(
        f'<div class="transcript-card" style="padding: 1rem; max-height: 480px; overflow-y: auto;">{"".join(box_items)}</div>',
        unsafe_allow_html=True,
    )


def format_srt_timestamp(seconds: float) -> str:
    """Format float seconds into valid SubRip (SRT) timestamp HH:MM:SS,mmm."""
    if seconds < 0:
        seconds = 0.0
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis >= 1000:
        millis = 999
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def generate_srt_subtitles(segments: List[Dict[str, Any]]) -> str:
    """
    Convert transcript segments into a valid SubRip (.srt) subtitle stream.

    Args:
        segments: List of segment dictionaries containing 'start', 'end', and 'text'.

    Returns:
        Standard multi-block formatted SRT string.
    """
    blocks: List[str] = []
    idx = 1
    for seg in segments:
        text = str(seg.get("text", "")).strip()
        if not text:
            continue
        start_ts = format_srt_timestamp(float(seg.get("start", 0.0)))
        end_ts = format_srt_timestamp(float(seg.get("end", 0.0)))
        blocks.append(f"{idx}\n{start_ts} --> {end_ts}\n{text}\n")
        idx += 1
    return "\n".join(blocks)


def render_export_buttons(payload: Dict[str, Any], audio_name: Optional[str] = None) -> None:
    """Render JSON, TXT Show Notes, and SRT Subtitle download buttons."""
    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">COGNITION EXPORT</div>', unsafe_allow_html=True)
    exp_col1, exp_col2, exp_col3 = st.columns(3)
    base_name = os.path.splitext(audio_name or "stream")[0]
    with exp_col1:
        st.download_button(
            "DOWNLOAD JSON",
            data=json.dumps(payload, indent=2),
            file_name=f"swaram_{base_name}.json",
            mime="application/json",
            use_container_width=True,
        )
    with exp_col2:
        st.download_button(
            "DOWNLOAD NOTES",
            data=generate_formatted_txt_notes(payload),
            file_name=f"swaram_{base_name}_notes.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with exp_col3:
        srt_subtitles = generate_srt_subtitles(payload.get("transcript", []))
        st.download_button(
            "DOWNLOAD .SRT",
            data=srt_subtitles,
            file_name=f"swaram_{base_name}.srt",
            mime="text/plain",
            use_container_width=True,
        )
