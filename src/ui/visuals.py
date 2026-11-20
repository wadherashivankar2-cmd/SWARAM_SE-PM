"""
SWARAM // Visual Emotion Arc, Diagnostics, & Editorial Written Studio Module.
Renders compact signal telemetry ribbons, collapsible diagnostics drawers,
spacious editorial executive briefs, semantic chapter timelines, and live transcript readers.
"""

import json
import os
from typing import Any, Dict, List, Optional
import streamlit as st
from src.ui.theme import (
    format_timestamp,
    generate_executive_html_report,
    generate_formatted_markdown_notes,
    generate_formatted_txt_notes,
    get_emotion_pill_html,
)
from src.ui.player import render_compact_audio_strip

EMOTION_COLORS = {
    "joy": "#10B981",       # Emerald
    "surprise": "#F59E0B",  # Amber
    "neutral": "#6B7280",   # Neutral Slate
    "sadness": "#3B82F6",   # Electric Blue
    "anger": "#EF4444",     # Vivid Red
    "fear": "#EC4899",      # Pink
    "disgust": "#8B5CF6",   # Violet
}

# Vector SVG icon constants
SVG_BOOK_OPEN = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"></path><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"></path></svg>'
SVG_LAYERS = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline></svg>'
SVG_TABLE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="3" y1="9" x2="21" y2="9"></line><line x1="3" y1="15" x2="21" y2="15"></line><line x1="9" y1="3" x2="9" y2="21"></line><line x1="15" y1="3" x2="15" y2="21"></line></svg>'
SVG_ACTIVITY = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>'
SVG_MESSAGE_SQUARE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path></svg>'
SVG_MIC = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path><path d="M19 10v2a7 7 0 0 1-14 0v-2"></path><line x1="12" y1="19" x2="12" y2="23"></line><line x1="8" y1="23" x2="16" y2="23"></line></svg>'
SVG_ARROW_UP = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"></line><polyline points="5 12 12 5 19 12"></polyline></svg>'


def detect_inflections(segments: List[Dict[str, Any]], top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Detect cognitive signal inflections and affective peaks from transcript segments.
    Deduplicates candidates so short audio segments never show duplicate cards.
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
                "type": "VOCAL SURGE // ACOUSTIC EMPHASIS ON NEUTRAL WORDS",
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
        # 3. Polarity Reversal (Positive <-> Negative)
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
        # 4. High-Confidence Affective Peak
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

    # Deduplicate candidates within 4.0s of each other or identical texts
    candidates.sort(key=lambda x: x["score"], reverse=True)
    deduped: List[Dict[str, Any]] = []
    used_starts: List[float] = []
    used_texts: set = set()

    for c in candidates:
        norm_txt = c["text"].strip().lower()[:35]
        if norm_txt in used_texts:
            continue
        if not any(abs(c["start"] - s) < 4.0 for s in used_starts):
            deduped.append(c)
            used_starts.append(c["start"])
            used_texts.add(norm_txt)
            if len(deduped) >= top_k:
                break

    # If no sharp shifts found, fallback to highest confidence segments
    if not deduped:
        sorted_segs = sorted(segments, key=lambda s: float(s.get("confidence", 0)), reverse=True)
        for s in sorted_segs:
            norm_txt = s.get("text", "").strip().lower()[:35]
            if norm_txt in used_texts:
                continue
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
            used_texts.add(norm_txt)
            if len(deduped) >= top_k:
                break

    return deduped


def render_signal_ribbon(payload: Dict[str, Any]) -> None:
    """
    Tier 1: Merge stream telemetry & acoustic pacing into a single compact horizontal 6-pill status bar.
    Takes 60% less vertical height and eliminates visual clutter.
    """
    metadata = payload.get("metadata", {})
    tone = payload.get("tone_summary", {})
    pacing = payload.get("pacing", {})

    st.markdown('<div class="hero-sub" style="margin-bottom: 0.45rem;">SIGNAL TELEMETRY RIBBON</div>', unsafe_allow_html=True)
    c1, c2, c3, c4, c5, c6 = st.columns(6)

    pacing_lbl = pacing.get("pacing_label", "OPTIMAL")
    pacing_color = "#10B981" if pacing_lbl == "OPTIMAL" else ("#F59E0B" if pacing_lbl == "DELIBERATE" else "#EF4444")

    metrics = [
        ("DURATION", f"{metadata.get('duration_seconds', 0)}s", ""),
        ("ENGINE", f"{metadata.get('model_size', 'base').upper()}", "color: #A5B4FC;"),
        ("DOMINANT TONE", f"{tone.get('dominant_emotion', 'NEUTRAL').upper()}", "color: #818CF8;"),
        ("CADENCE", f"{pacing.get('overall_wpm', 0.0)} WPM", f"color: {pacing_color};"),
        ("SPEECH DENSITY", f"{pacing.get('speech_density_pct', 0.0)}%", ""),
        ("CONFIDENCE", f"{tone.get('average_confidence', 0)*100:.1f}%", "color: #10B981;"),
    ]

    for col, (lbl, val, style) in zip([c1, c2, c3, c4, c5, c6], metrics):
        with col:
            st.markdown(
                f'<div class="compact-ribbon-tile">'
                f'<div class="compact-ribbon-label">{lbl}</div>'
                f'<div class="compact-ribbon-val" style="{style}">{val}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
    st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)


def render_system_profiler(payload: Dict[str, Any]) -> None:
    """
    Render live SE-PM engineering telemetry and latency profiler expander.
    Displays stage breakdowns (ASR, Prosody, NLP, Summary), Real-Time Factor (RTF), and Cache status.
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
            f'onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_start});}}">'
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
    Deduplicated to prevent repeat cards.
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
            f'<button class="play-chapter-btn" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({item["start"]});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({item["start"]});}}">'
            f'▶ JUMP TO SIGNAL'
            f'</button>'
            f'</div>'
            f'</div>'
        )
        with col:
            st.markdown(card_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)


def render_diagnostics_drawer(payload: Dict[str, Any]) -> None:
    """
    Tier 1: Sleek, collapsed-by-default drawer grouping NFR profiler, emotional trajectory,
    and cognitive inflection radar. Keeps technical diagnostics accessible without visual clutter.
    """
    telemetry = payload.get("telemetry", {})
    rtf = telemetry.get("real_time_factor", 0.0)
    cache_status = telemetry.get("cache_status", "COLD_INFERENCE")

    drawer_title = f"[ + EXPAND ACOUSTIC & NFR DIAGNOSTICS // RTF: {rtf:.3f}x • {cache_status} ]"
    with st.expander(drawer_title, expanded=False):
        render_system_profiler(payload)
        render_emotional_trajectory(payload)
        render_inflection_radar(payload)


def render_executive_brief(payload: Dict[str, Any]) -> None:
    """
    Tier 2: Render full-width highlighted editorial hero card for Executive Brief & Key Takeaways.
    Uses deep obsidian-indigo gradient, 3px solid #8B5CF6 accent edge, numbered pill badges,
    and deduplicated pull-quote highlights.
    """
    brief_data = payload.get("executive_brief", {})
    bullets = brief_data.get("summary_bullets", [])
    quotes = brief_data.get("pull_quotes", [])

    if not bullets and not quotes:
        return

    # Deduplicate bullets
    seen_bullets = set()
    unique_bullets = []
    for b in bullets:
        clean_b = str(b).strip()
        norm_b = clean_b.lower()[:40]
        if norm_b not in seen_bullets and len(clean_b) > 5:
            seen_bullets.add(norm_b)
            unique_bullets.append(clean_b)

    # Deduplicate quotes
    seen_quotes = set()
    unique_quotes = []
    for q in quotes:
        clean_q = str(q.get("text") or q.get("quote") or q.get("transcript") or q.get("sentence") or "").strip()
        if not clean_q:
            continue
        norm_q = clean_q.lower()[:35]
        q_start = float(q.get("start", 0.0))
        if norm_q not in seen_quotes and not any(abs(q_start - float(u.get("start", 0.0))) < 4.0 for u in unique_quotes):
            seen_quotes.add(norm_q)
            q_copy = dict(q)
            q_copy["text"] = clean_q
            unique_quotes.append(q_copy)

    bullet_items = "".join(
        f'<div class="brief-bullet-item">'
        f'<span class="brief-bullet-pill">0{i+1}</span>'
        f'<span class="brief-bullet-text">{bullet}</span>'
        f'</div>'
        for i, bullet in enumerate(unique_bullets[:3])
    )

    quotes_html = ""
    if unique_quotes:
        cards_list = []
        for q in unique_quotes[:3]:
            q_sec = float(q.get("start", 0.0))
            q_txt = str(q.get("text", "")).strip()
            if not q_txt:
                continue
            q_ts = format_timestamp(q_sec)
            card = (
                f'<div style="background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); border-radius: 8px; padding: 1rem 1.15rem; display: flex; flex-direction: column; justify-content: space-between;">'
                f'<div style="font-size: 0.94rem; line-height: 1.6; color: #F3F4F6; font-style: italic; margin-bottom: 0.85rem;">&ldquo;{q_txt}&rdquo;</div>'
                f'<div style="display: flex; justify-content: space-between; align-items: center; padding-top: 0.45rem; border-top: 1px solid rgba(255,255,255,0.05);">'
                f'<span class="timestamp-badge" style="font-size: 0.68rem;">[ {q_ts} ]</span>'
                f'<button class="play-chapter-btn" style="padding: 0.2rem 0.55rem; font-size: 0.68rem;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({q_sec});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({q_sec});}}">▶ PLAY QUOTE</button>'
                f'</div>'
                f'</div>'
            )
            cards_list.append(card)
        if cards_list:
            quote_cards = "".join(cards_list)
            quotes_html = (
                f'<div style="margin-top: 1.35rem; padding-top: 1.15rem; border-top: 1px solid rgba(255,255,255,0.08);">'
                f'<div style="font-family: \'SF Mono\', monospace; font-size: 0.7rem; letter-spacing: 0.14em; color: #A5B4FC; text-transform: uppercase; margin-bottom: 0.75rem;">STANDOUT PULL-QUOTE HIGHLIGHTS</div>'
                f'<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1rem;">{quote_cards}</div>'
                f'</div>'
            )

    hero_card_html = (
        f'<div class="editorial-brief-hero">'
        f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.15rem; flex-wrap: wrap; gap: 0.5rem;">'
        f'<span class="mono-stamp" style="color: #C4B5FD; border-color: rgba(139,92,246,0.4); font-weight: 600; background: rgba(99,102,241,0.14); padding: 0.3rem 0.75rem;">● EXECUTIVE BRIEF // COGNITIVE SYNTHESIS</span>'
        f'<span class="mono-stamp" style="font-size: 0.68rem; color: #818CF8;">AI SYNTHESIZED DISCOURSE</span>'
        f'</div>'
        f'<div class="brief-bullet-list">{bullet_items}</div>'
        f'{quotes_html}'
        f'</div>'
    )
    st.markdown(hero_card_html, unsafe_allow_html=True)


def render_chapter_timeline(chapters: List[Dict[str, Any]]) -> None:
    """
    Tier 2: Render semantic chapter timeline in spacious editorial cards.
    Clear typographic hierarchy with large titles, reading summaries, and subtle subtext indicators.
    """
    st.markdown(
        f'<div class="hero-sub" style="margin-bottom: 0.85rem;">SEMANTIC CHAPTER TIMELINE ({len(chapters)} CHAPTERS IDENTIFIED)</div>',
        unsafe_allow_html=True,
    )
    for ch in chapters:
        s_str = format_timestamp(ch.get("start", 0))
        e_str = format_timestamp(ch.get("end", 0))
        s_sec = ch.get("start", 0)
        pill = get_emotion_pill_html(ch.get("emotion", "neutral"), ch.get("confidence", 0.0))
        wpm_tag = f'<span class="mono-stamp" style="color: #A5B4FC; font-size: 0.68rem;">{ch["wpm"]} WPM</span>' if ch.get("wpm") else ""
        has_subtext = any(s.get("dissonance_type") in ("VOCAL_SURGE", "DEADPAN_SUBTEXT") for s in ch.get("segments", []))
        subtext_tag = '<span class="mono-stamp" style="color: #F472B6; border-color: rgba(236,72,153,0.45); font-size: 0.68rem;">⚡ SUBTEXT</span>' if has_subtext else ""

        card_html = (
            f'<div class="editorial-chapter-card">'
            f'<div class="card-header-bar">'
            f'<span class="timestamp-badge">[ {s_str} → {e_str} ]</span>'
            f'<div style="display:flex; align-items:center; gap:0.5rem;">{subtext_tag}{wpm_tag}{pill}'
            f'<button class="play-chapter-btn" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_sec});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_sec});}}">▶ PLAY CHAPTER</button></div>'
            f'</div>'
            f'<div class="editorial-chapter-title">{ch.get("title", "Untitled Chapter")}</div>'
            f'<div class="editorial-chapter-text">{ch.get("text", "")}</div>'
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
                        f'<button class="play-chapter-btn" style="padding: 0.15rem 0.45rem; font-size: 0.65rem;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_start});}}">▶ JUMP</button>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )


def render_transcript_search(transcript: List[Dict[str, Any]]) -> None:
    """
    Tier 2: Dedicated live interactive transcript reader pane with sticky keyword search,
    clickable timestamp jump pills, and clean paragraph spacing.
    """
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.75rem;">LIVE INTERACTIVE TRANSCRIPT READER</div>', unsafe_allow_html=True)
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
                f'<div style="margin-bottom: 1.15rem; padding-bottom: 1rem; border-bottom: 1px solid rgba(255,255,255,0.06);">'
                f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.35rem;">'
                f'<div style="display:flex; gap:0.4rem; align-items:center;">'
                f'<span class="timestamp-badge" style="cursor: pointer;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_start});}}">[ {ts_str} ]</span>'
                f'<span class="mono-stamp" style="font-size: 0.68rem; color: #818CF8;">{em_str}</span>'
                f'{diss_badge}'
                f'</div>'
                f'<button class="play-chapter-btn" style="padding: 0.15rem 0.45rem; font-size: 0.65rem;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_start});}}">▶ JUMP</button>'
                f'</div>'
                f'<div style="color: #E0E7FF; font-size: 0.95rem; line-height: 1.65;">{s.get("text", "")}</div>'
                f'</div>'
            )
            box_items.append(item_html)
    else:
        box_items = ['<div style="color: #9CA3AF; font-size: 0.85rem; font-family: monospace;">NO MATCHING SEGMENTS FOUND</div>']

    st.markdown(
        f'<div class="transcript-card" style="padding: 1.25rem; max-height: 640px; overflow-y: auto;">{"".join(box_items)}</div>',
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


def render_concept_network_svg(data: Dict[str, Any], accent_hex: str = "#FACC15") -> str:
    """
    Build a clean, responsive inline SVG concept knowledge graph directly from chapters and speakers.
    Center hub: Audio filename / core topic in accent_hex (truncated to max 26 chars).
    Left/Right radial nodes: Semantic chapter titles (max 30 chars), WPM badges, and dominant speakers.
    Connected via smooth cubic Bézier curves (stroke="url(#swaram-flow)") with hover glow animations.
    Gracefully handles 1-chapter through 6+ chapters with +N more indicator.
    """
    meta = data.get("metadata", {})
    brief = data.get("executive_brief", {})
    chapters = data.get("chapters", [])
    transcript = data.get("transcript", [])

    file_name = meta.get("file_name", "AUDIO COGNITION HUB")
    brief_title = brief.get("title", file_name)
    hub_title = brief_title if len(brief_title) <= 26 else (brief_title[:24] + "…")

    nodes = []
    if chapters:
        max_display = 6
        total_chapters = len(chapters)
        has_more = total_chapters > max_display
        slice_limit = (max_display - 1) if has_more else max_display

        for idx, ch in enumerate(chapters[:slice_limit]):
            c_title = ch.get("title", f"Topic {idx+1}")
            clean_ch_title = c_title if len(c_title) <= 30 else (c_title[:28] + "…")
            ch_dur = max(0.1, float(ch.get("end", 0.0)) - float(ch.get("start", 0.0)))
            words = len(ch.get("text", "").split())
            wpm = int(round((words / ch_dur) * 60))
            em = str(ch.get("emotion", "neutral")).upper()

            spk = "SPEAKER 01"
            ch_segs = ch.get("segments", [])
            if ch_segs:
                spk = ch_segs[0].get("speaker", "SPEAKER 01")
            elif transcript:
                ch_start = float(ch.get("start", 0.0))
                for s in transcript:
                    if abs(float(s.get("start", 0.0)) - ch_start) < 2.0:
                        spk = s.get("speaker", "SPEAKER 01")
                        break
            nodes.append({
                "title": clean_ch_title,
                "wpm": wpm,
                "speaker": spk,
                "emotion": em,
            })

        if has_more:
            remaining = total_chapters - slice_limit
            nodes.append({
                "title": f"+{remaining} More Chapter Segments",
                "wpm": 0,
                "speaker": "MULTI-SPEAKER",
                "emotion": "OVERVIEW",
            })
    else:
        bullets = brief.get("summary_bullets", [])
        if bullets:
            for i, b in enumerate(bullets[:4]):
                clean_b = b if len(b) <= 30 else (b[:28] + "…")
                nodes.append({"title": clean_b, "wpm": 135, "speaker": f"SPEAKER 0{(i%2)+1}", "emotion": "NEUTRAL"})
        else:
            nodes = [
                {"title": "Signal Acquisition", "wpm": 140, "speaker": "SPEAKER 01", "emotion": "NEUTRAL"},
                {"title": "Acoustic Dynamics", "wpm": 155, "speaker": "SPEAKER 02", "emotion": "OPTIMAL"},
                {"title": "Semantic Takeaways", "wpm": 130, "speaker": "SPEAKER 01", "emotion": "SYNTHESIS"},
            ]

    # Clean distribution across left and right
    if len(nodes) == 1:
        left_nodes = [nodes[0]]
        right_nodes = []
    elif len(nodes) == 2:
        left_nodes = [nodes[0]]
        right_nodes = [nodes[1]]
    else:
        mid = (len(nodes) + 1) // 2
        left_nodes = nodes[:mid]
        right_nodes = nodes[mid:]

    def get_y_coords(count: int) -> List[int]:
        if count <= 1:
            return [130]
        elif count == 2:
            return [80, 180]
        else:
            return [50, 130, 210]

    left_ys = get_y_coords(len(left_nodes))
    right_ys = get_y_coords(len(right_nodes))

    paths_svg = []
    nodes_svg = []

    for node, ny in zip(left_nodes, left_ys):
        paths_svg.append(
            f'<path d="M 414 130 C 330 130, 330 {ny}, 280 {ny}" stroke="url(#swaram-flow)" stroke-width="2" fill="none" class="concept-edge" />'
        )
        subtitle = f"{node['wpm']} WPM • {node['speaker']} • {node['emotion']}" if node['wpm'] > 0 else f"{node['speaker']} • {node['emotion']}"
        nodes_svg.append(f"""
        <g class="concept-node" transform="translate(50, {ny - 24})">
            <rect width="230" height="48" rx="8" fill="#151821" stroke="#262B38" stroke-width="1.2" class="concept-rect" />
            <text x="12" y="21" font-size="13" font-weight="600" fill="#F8FAFC">{node['title']}</text>
            <text x="12" y="37" font-family="'SF Mono', 'Fira Code', monospace" font-size="8" fill="#94A3B8">{subtitle}</text>
        </g>
        """)

    for node, ny in zip(right_nodes, right_ys):
        paths_svg.append(
            f'<path d="M 506 130 C 590 130, 590 {ny}, 640 {ny}" stroke="url(#swaram-flow)" stroke-width="2" fill="none" class="concept-edge" />'
        )
        subtitle = f"{node['wpm']} WPM • {node['speaker']} • {node['emotion']}" if node['wpm'] > 0 else f"{node['speaker']} • {node['emotion']}"
        nodes_svg.append(f"""
        <g class="concept-node" transform="translate(640, {ny - 24})">
            <rect width="230" height="48" rx="8" fill="#151821" stroke="#262B38" stroke-width="1.2" class="concept-rect" />
            <text x="12" y="21" font-size="13" font-weight="600" fill="#F8FAFC">{node['title']}</text>
            <text x="12" y="37" font-family="'SF Mono', 'Fira Code', monospace" font-size="8" fill="#94A3B8">{subtitle}</text>
        </g>
        """)

    svg_content = f"""<svg viewBox="0 0 920 260" width="100%" height="260" xmlns="http://www.w3.org/2000/svg" style="background: transparent; border-radius: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Inter', sans-serif; max-height: 310px; width: 100%;">
    <defs>
        <linearGradient id="swaram-flow" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stop-color="{accent_hex}" stop-opacity="0.8" />
            <stop offset="50%" stop-color="{accent_hex}" stop-opacity="0.4" />
            <stop offset="100%" stop-color="{accent_hex}" stop-opacity="0.15" />
        </linearGradient>
        <filter id="hub-glow" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="6" result="blur" />
            <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
        <style>
            .concept-node {{ cursor: pointer; transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1); }}
            .concept-node:hover .concept-rect {{ stroke: {accent_hex} !important; filter: drop-shadow(0 0 10px {accent_hex}66); }}
            .concept-node:hover text {{ fill: #FFFFFF !important; }}
            .concept-edge {{ stroke-dasharray: 6 3; animation: flow-dash 18s linear infinite; }}
            @keyframes flow-dash {{ to {{ stroke-dashoffset: -100; }} }}
        </style>
    </defs>

    <!-- Connector Paths -->
    {''.join(paths_svg)}

    <!-- Center Knowledge Hub -->
    <g class="concept-hub" style="cursor: pointer;">
        <circle cx="460" cy="130" r="54" fill="none" stroke="{accent_hex}" stroke-width="1.2" opacity="0.35">
            <animate attributeName="r" values="50;58;50" dur="3.5s" repeatCount="indefinite" />
            <animate attributeName="opacity" values="0.45;0.12;0.45" dur="3.5s" repeatCount="indefinite" />
        </circle>
        <circle cx="460" cy="130" r="46" fill="#151821" stroke="{accent_hex}" stroke-width="2.5" filter="url(#hub-glow)" />
        <text x="460" y="123" text-anchor="middle" font-family="'SF Mono', 'Fira Code', monospace" font-size="10.5" font-weight="700" fill="{accent_hex}">{hub_title}</text>
        <text x="460" y="139" text-anchor="middle" font-family="'SF Mono', 'Fira Code', monospace" font-size="8" letter-spacing="0.12em" fill="#94A3B8">SEMANTIC CORE</text>
    </g>

    <!-- Radial Chapter & Speaker Nodes -->
    {''.join(nodes_svg)}
</svg>"""
    return svg_content


def render_export_buttons(payload: Dict[str, Any], audio_name: Optional[str] = None) -> None:
    """Render JSON, Markdown Notes, Executive Dossier HTML, and SRT Subtitle download buttons."""
    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)
    st.markdown('<div class="hero-sub" style="margin-bottom: 0.65rem;">COGNITION EXPORT // CURRENT LANGUAGE</div>', unsafe_allow_html=True)
    exp_col1, exp_col2, exp_col3, exp_col4 = st.columns(4)
    base_name = os.path.splitext(audio_name or "stream")[0]
    lang_suffix = f"_{payload.get('metadata', {}).get('language_code', 'en')}"
    with exp_col1:
        st.download_button(
            "DOWNLOAD JSON",
            data=json.dumps(payload, indent=2, ensure_ascii=False),
            file_name=f"swaram_{base_name}{lang_suffix}.json",
            mime="application/json",
            use_container_width=True,
        )
    with exp_col2:
        st.download_button(
            "DOWNLOAD NOTES (.MD)",
            data=generate_formatted_markdown_notes(payload),
            file_name=f"swaram_{base_name}{lang_suffix}_notes.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with exp_col3:
        st.download_button(
            "DOWNLOAD DOSSIER (.HTML)",
            data=generate_executive_html_report(payload),
            file_name=f"swaram_{base_name}{lang_suffix}_dossier.html",
            mime="text/html",
            key="dl_dossier_export_row",
            use_container_width=True,
        )
    with exp_col4:
        srt_subtitles = generate_srt_subtitles(payload.get("transcript", []))
        st.download_button(
            "DOWNLOAD .SRT",
            data=srt_subtitles,
            file_name=f"swaram_{base_name}{lang_suffix}.srt",
            mime="text/plain",
            key="dl_srt_export_row",
            use_container_width=True,
        )


# Backward-compatible aliases
render_executive_brief_hero = render_executive_brief
render_telemetry_bar = render_signal_ribbon
render_speech_dynamics = lambda payload: None


def assign_speaker_turns(segments: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Assign speaker turn attribution across transcript segments.
    Preserves existing seg['speaker'] if present. Otherwise infers turns
    ('SPEAKER 01', 'SPEAKER 02', 'SPEAKER 03') using:
      - Inter-segment pause gaps (> 1.0s)
      - Vocal energy delta shifts (> 0.28)
      - Q&A punctuation shifts (previous text ends with '?')
    """
    if not segments:
        return []

    speakers = ["SPEAKER 01", "SPEAKER 02", "SPEAKER 03"]
    current_spk_idx = 0
    annotated: List[Dict[str, Any]] = []

    for i, seg in enumerate(segments):
        s = dict(seg)
        if s.get("speaker"):
            annotated.append(s)
            continue

        if i > 0:
            prev = annotated[i - 1]
            prev_end = float(prev.get("end", 0.0))
            curr_start = float(s.get("start", 0.0))
            pause_gap = max(0.0, curr_start - prev_end)

            prev_energy = float(prev.get("vocal_energy", 0.35))
            curr_energy = float(s.get("vocal_energy", 0.35))
            energy_shift = abs(curr_energy - prev_energy)

            prev_text = str(prev.get("text", "")).strip()
            is_question = prev_text.endswith("?")

            trigger_turn = is_question or (pause_gap > 1.0) or (energy_shift > 0.28)

            if trigger_turn:
                if pause_gap > 2.5 and energy_shift > 0.35 and len(speakers) > 2:
                    current_spk_idx = (current_spk_idx + 2) % len(speakers)
                else:
                    current_spk_idx = (current_spk_idx + 1) % 2

        s["speaker"] = speakers[current_spk_idx]
        annotated.append(s)

    return annotated


def render_action_bar(payload: Dict[str, Any], audio_name: Optional[str] = None) -> None:
    """
    Render clean, centered Action Bar featuring:
    - Huge High-Contrast CTA (type="primary", complementary --toggle-contrast): OPEN FULL NOTES & MODULES
    - Secondary buttons (--color-b): DOWNLOAD JSON, DOWNLOAD NOTES (.MD), DOWNLOAD .SRT
    """
    base_name = os.path.splitext(audio_name or "stream")[0]
    lang_suffix = f"_{payload.get('metadata', {}).get('language_code', 'en')}"

    st.markdown('<div class="action-bar-card">', unsafe_allow_html=True)
    if st.button("OPEN FULL NOTES & MODULES", type="primary", key="toggle_notes_open", use_container_width=True):
        st.session_state["show_notes_studio"] = True
        st.rerun()

    st.markdown('<div style="margin-top: 0.75rem;"></div>', unsafe_allow_html=True)
    c_json, c_notes, c_dossier, c_srt = st.columns([1, 1.15, 1.25, 1], gap="small")
    with c_json:
        st.download_button(
            "DOWNLOAD JSON",
            data=json.dumps(payload, indent=2, ensure_ascii=False),
            file_name=f"swaram_{base_name}{lang_suffix}.json",
            mime="application/json",
            key="dl_json_action_bar",
            use_container_width=True,
        )
    with c_notes:
        st.download_button(
            "DOWNLOAD NOTES (.MD)",
            data=generate_formatted_markdown_notes(payload),
            file_name=f"swaram_{base_name}{lang_suffix}_notes.md",
            mime="text/markdown",
            key="dl_notes_action_bar",
            use_container_width=True,
        )
    with c_dossier:
        st.download_button(
            "DOWNLOAD DOSSIER (.HTML)",
            data=generate_executive_html_report(payload),
            file_name=f"swaram_{base_name}{lang_suffix}_dossier.html",
            mime="text/html",
            key="dl_dossier_action_bar",
            use_container_width=True,
        )
    with c_srt:
        srt_subtitles = generate_srt_subtitles(payload.get("transcript", []))
        st.download_button(
            "DOWNLOAD .SRT",
            data=srt_subtitles,
            file_name=f"swaram_{base_name}{lang_suffix}.srt",
            mime="text/plain",
            key="dl_srt_action_bar",
            use_container_width=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)


def render_language_studio_bar(current_lang: str, language_map: Dict[str, str]) -> str:
    """Render single clean 56-language selectbox dropdown without quick-pill clutter."""
    active_lang = st.session_state.get("selected_language", current_lang or "en")
    options = list(language_map.keys()) if language_map else ["en"]
    curr_idx = options.index(active_lang) if active_lang in options else 0

    def _on_dropdown_change():
        chosen = st.session_state.get("lang_select_dropdown")
        if chosen:
            st.session_state["selected_language"] = chosen

    st.selectbox(
        "🌐 OUTPUT LANGUAGE (56 LANGUAGES)",
        options=options,
        index=curr_idx,
        format_func=lambda c: f"{language_map.get(c, c)}",
        key="lang_select_dropdown",
        on_change=_on_dropdown_change,
        label_visibility="collapsed",
    )
    return st.session_state.get("selected_language", active_lang)


def render_fullscreen_notes_studio(
    data: Dict[str, Any],
    theme_mode: str = "dark",
    audio_name: Optional[str] = None,
    language_map: Optional[Dict[str, str]] = None,
    audio_path: Optional[str] = None,
) -> None:
    """
    Render wide, distraction-free, high-legibility Structured Notes & Modules Studio.
    Contains:
      - Unified Header Bar with title, single 56-language dropdown, and hide button
      - Module 01: Executive Synthesis & Key Takeaways
      - Module 02: Structured Chapter & Pacing Matrix (Interactive Table)
      - Module 03: Affective Emotion Arc & Vocal Energy Trajectory (Altair chart strictly in --color-c)
      - Module 04: Complete Annotated Transcript Notes with keyword search filter & export bar
    """
    brief = data.get("executive_brief", {})
    chapters = data.get("chapters", [])
    transcript = data.get("transcript", [])
    meta = data.get("metadata", {})
    tone = data.get("tone_summary", {})
    pacing = data.get("pacing", {})

    accent_map = {"dark": "#FACC15", "light": "#D97706", "vibrant": "#FDE047"}
    accent_hex = accent_map.get(theme_mode.lower(), "#FACC15")
    annotated_transcript = assign_speaker_turns(transcript)

    st.markdown('<span id="swaram-notes-active" style="display:none;position:absolute;width:0;height:0;"></span>', unsafe_allow_html=True)
    st.markdown('<div class="fullscreen-reader-container">', unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # 1. TOP CONTROL BAR // CLOSE BUTTON + AUDIO STRIP + LANGUAGE + HISTORY
    # -------------------------------------------------------------------------
    st.markdown('<div class="notes-close-wrapper">', unsafe_allow_html=True)
    if st.button("✕ CLOSE NOTES & RETURN TO METRICS", type="primary", key="toggle_notes_close", use_container_width=True):
        st.session_state["show_notes_studio"] = False
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    from src.pipeline import list_cached_analyses
    from src.translator import LANGUAGE_CATALOG
    all_cached = list_cached_analyses("data/cache")
    primary_sessions = [
        s for s in all_cached
        if not any(os.path.splitext(os.path.basename(s["cache_path"]))[0].endswith(f"_{code}") for code in LANGUAGE_CATALOG if code != "en")
    ]

    lang_dict = language_map or {}
    options = list(lang_dict.keys()) if lang_dict else ["en"]
    active_lang = st.session_state.get("selected_language", "en")
    curr_idx = options.index(active_lang) if active_lang in options else 0
    audio_target = audio_path or st.session_state.get("active_audio_path")

    if primary_sessions:
        ctrl_audio, ctrl_lang, ctrl_hist = st.columns([10, 5, 5], gap="small")
    else:
        ctrl_audio, ctrl_lang = st.columns([13, 7], gap="medium")
        ctrl_hist = None

    with ctrl_audio:
        if audio_target and (isinstance(audio_target, bytes) or os.path.exists(str(audio_target))):
            render_compact_audio_strip(audio_target, accent_color=accent_hex)
        else:
            st.markdown(
                f'<div style="height: 56px; display: flex; align-items: center; padding: 0 1rem; background: var(--color-b); border: 1px solid var(--color-b-border); border-radius: 10px; font-family: monospace; font-size: 0.78rem; color: var(--text-muted);">'
                f'AUDIO STREAM: {audio_name or "ACTIVE SESSION"}'
                f'</div>',
                unsafe_allow_html=True,
            )

    with ctrl_lang:
        def _on_studio_lang_change():
            chosen = st.session_state.get("studio_lang_select")
            if chosen and chosen != st.session_state.get("selected_language"):
                st.session_state["selected_language"] = chosen

        st.selectbox(
            "🌐 OUTPUT LANGUAGE (56 LANGUAGES)",
            options=options,
            index=curr_idx,
            format_func=lambda c: lang_dict.get(c, c),
            key="studio_lang_select",
            on_change=_on_studio_lang_change,
            label_visibility="collapsed",
        )

    if ctrl_hist is not None:
        with ctrl_hist:
            hist_labels = [
                f"{s['file_name']} ({s['total_chapters']} ch • {int(s['duration_seconds'])}s)"
                for s in primary_sessions
            ]
            current_file = audio_name or st.session_state.get("active_audio_name", "")
            active_hist_idx = 0
            for i, s in enumerate(primary_sessions):
                if s["file_name"] == current_file or current_file in s["file_name"] or s["file_name"] in current_file:
                    active_hist_idx = i
                    break

            def _on_studio_hist_change():
                sel_idx = st.session_state.get("studio_hist_select")
                if sel_idx is not None and sel_idx < len(primary_sessions):
                    sel_entry = primary_sessions[sel_idx]
                    with open(sel_entry["cache_path"], "r", encoding="utf-8") as f:
                        st.session_state.pipeline_results = json.load(f)
                    meta_new = st.session_state.pipeline_results.get("metadata", {})
                    st.session_state.active_audio_name = meta_new.get("file_name", sel_entry["file_name"])
                    st.session_state.active_audio_path = meta_new.get("file_path", None)
                    st.rerun()

            st.selectbox(
                "🕘 SESSION HISTORY",
                options=range(len(primary_sessions)),
                index=active_hist_idx,
                format_func=lambda i: f"🕘 {hist_labels[i]}",
                key="studio_hist_select",
                on_change=_on_studio_hist_change,
                label_visibility="collapsed",
            )

    # -------------------------------------------------------------------------
    # 2. DOCUMENT TITLE & EXECUTIVE SUMMARY (<h1> + Lead Paragraph + Bullets)
    # -------------------------------------------------------------------------
    title = brief.get("title") or f"Cognitive Synthesis // {meta.get('file_name', audio_name or 'Audio Stream')}"
    dur_sec = float(meta.get("duration_seconds", 0.0))
    dur_str = f"{int(dur_sec // 60)}M {int(dur_sec % 60):02d}S" if dur_sec >= 60 else f"{int(dur_sec)}S"
    distinct_speakers = list(dict.fromkeys(s.get("speaker", "SPEAKER 01") for s in annotated_transcript))
    spk_cnt = len(distinct_speakers)
    spk_str = f"{spk_cnt} {'SPEAKER' if spk_cnt == 1 else 'SPEAKERS'}"
    dominant_tone = str(tone.get("dominant_emotion", "OPTIMAL")).upper()
    active_lang_name = lang_dict.get(active_lang, active_lang.upper())

    st.markdown(
        f"""<div class="notes-doc-header" id="executive-summary" style="margin-top: 24px; margin-bottom: 20px;">
            <h1 class="notes-doc-title">{title}</h1>
            <div class="notes-doc-subtitle">
                <span>⏱ {dur_str}</span>
                <span style="opacity: 0.5;">•</span>
                <span>👥 {spk_str}</span>
                <span style="opacity: 0.5;">•</span>
                <span>🎭 {dominant_tone}</span>
                <span style="opacity: 0.5;">•</span>
                <span>🌐 {active_lang_name}</span>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )

    summary_para = brief.get("summary_paragraph", "")
    if not summary_para and chapters:
        summary_para = " ".join([c.get("text", "") for c in chapters[:3]])

    st.markdown(
        f"""<div class="fullscreen-module-card" style="padding: 24px 28px; margin-bottom: 24px;">
            <div class="fullscreen-module-header"><span class="module-icon-badge">{SVG_BOOK_OPEN}</span> EXECUTIVE SYNTHESIS & STRATEGIC TAKEAWAYS</div>
            <p class="fullscreen-summary-para" style="margin-bottom: 1.25rem;">{summary_para}</p>
        """,
        unsafe_allow_html=True,
    )

    bullets = brief.get("summary_bullets", [])
    if bullets:
        st.markdown('<div class="hero-sub" style="margin-bottom: 0.65rem; color: var(--text-muted);">CORE STRATEGIC TAKEAWAYS</div>', unsafe_allow_html=True)
        bullet_htmls = []
        for i, b in enumerate(bullets, 1):
            bullet_htmls.append(
                f'<div class="fullscreen-bullet-card">'
                f'<div class="brief-bullet-pill">{i:02d}</div>'
                f'<div class="fullscreen-bullet-text">{b}</div>'
                f'</div>'
            )
        st.markdown("".join(bullet_htmls), unsafe_allow_html=True)

    # Pull Quotes (only if non-empty text exists!)
    raw_quotes = brief.get("pull_quotes", [])
    valid_quotes = []
    for q in raw_quotes:
        q_txt = str(q.get("quote") or q.get("text") or q.get("transcript") or q.get("sentence") or "").strip()
        if q_txt:
            valid_quotes.append((q, q_txt))

    if valid_quotes:
        st.markdown('<div class="hero-sub" style="margin-top: 1.25rem; margin-bottom: 0.65rem; color: #A5B4FC;">STRATEGIC PULL-QUOTES & INFLECTIONS</div>', unsafe_allow_html=True)
        quote_htmls = []
        for q, q_txt in valid_quotes:
            q_start_sec = float(q.get("start", 0.0))
            q_start = format_timestamp(q_start_sec)
            q_em = str(q.get("emotion", "neutral")).upper()
            q_spk = q.get("speaker")
            if not q_spk:
                for s in annotated_transcript:
                    if abs(float(s.get("start", 0.0)) - q_start_sec) < 1.5:
                        q_spk = s.get("speaker", "SPEAKER 01")
                        break
                if not q_spk:
                    q_spk = "SPEAKER 01"

            em_color = EMOTION_COLORS.get(q_em.lower(), accent_hex)
            quote_htmls.append(
                f'<div class="fullscreen-callout speaker-utterance" data-speaker="{q_spk}" data-confidence="0.95" data-tone="{q_em}">'
                f'<div class="speaker-hover-tooltip">{SVG_MIC} {q_spk} • ACTIVE VOICE</div>'
                f'<div style="font-family: monospace; font-size: 0.72rem; letter-spacing: 0.12em; font-weight: 700; color: {accent_hex}; margin-bottom: 0.4rem;">'
                f'TIMESTAMP: {q_start} • DETECTED TONE: {q_em}'
                f'</div>'
                f'“{q_txt}”'
                f'<div class="speaker-pinned-bar">'
                f'<div style="font-family: \'SF Mono\', monospace; font-size: 0.74rem; font-weight: 700; color: var(--text-primary); display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap;">'
                f'<span>{SVG_MIC} SPOKEN BY: <strong style="color: var(--color-c);">{q_spk}</strong></span>'
                f'<span style="color: var(--text-muted);">|</span>'
                f'<span>TONE: <strong style="color: {em_color};">{q_em}</strong></span>'
                f'<span style="color: var(--text-muted);">|</span>'
                f'<span>TIMESTAMP: [{q_start}]</span>'
                f'</div>'
                f'<button class="play-chapter-btn" style="padding: 0.2rem 0.65rem; font-size: 0.7rem;" onclick="event.stopPropagation();if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({q_start_sec});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({q_start_sec});}}">▶ JUMP TO AUDIO</button>'
                f'</div>'
                f'</div>'
            )
        st.markdown("".join(quote_htmls), unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # -------------------------------------------------------------------------
    # 3. CHAPTER-BY-CHAPTER STRUCTURED NOTES (<h2> in Chronological Order)
    # -------------------------------------------------------------------------
    display_chapters = chapters if chapters else [{
        "id": 1,
        "title": "Full Audio Session",
        "start": 0.0,
        "end": dur_sec,
        "text": summary_para,
        "emotion": tone.get("dominant_emotion", "neutral"),
        "confidence": 0.9,
        "segments": annotated_transcript,
    }]

    st.markdown(
        f'<div class="hero-sub" id="chapter-1" style="margin-top: 28px; margin-bottom: 12px; font-size: 0.8rem; letter-spacing: 0.14em; color: var(--color-c);">'
        f'CHRONOLOGICAL CHAPTER NOTES ({len(display_chapters)} CHAPTERS IDENTIFIED)'
        f'</div>',
        unsafe_allow_html=True,
    )

    for idx, ch in enumerate(display_chapters, 1):
        c_id = ch.get("id", idx)
        s_sec = float(ch.get("start", 0.0))
        e_sec = float(ch.get("end", 0.0))
        s_str = format_timestamp(s_sec)
        e_str = format_timestamp(e_sec)
        c_title = ch.get("title", f"Chapter {idx}")
        c_summary = ch.get("text", "").strip()
        ch_dur = max(0.1, e_sec - s_sec)
        words = len(c_summary.split())
        wpm = ch.get("wpm") or int(round((words / ch_dur) * 60))
        em = ch.get("emotion", "neutral")
        conf = float(ch.get("confidence", 0.5))
        em_pill = get_emotion_pill_html(em, conf)

        ch_segs = ch.get("segments", [])
        if not ch_segs:
            is_last = (idx == len(display_chapters))
            ch_segs = [
                s for s in annotated_transcript
                if ((s_sec <= float(s.get("start", 0.0)) <= e_sec) if is_last else (s_sec <= float(s.get("start", 0.0)) < e_sec))
            ]
        if not ch_segs and annotated_transcript:
            closest = min(annotated_transcript, key=lambda s: abs(float(s.get("start", 0.0)) - s_sec))
            ch_segs = [closest]

        diss_types = [str(s.get("dissonance_type", "ALIGNED")) for s in ch_segs if str(s.get("dissonance_type", "ALIGNED")) != "ALIGNED"]
        if diss_types:
            subtext_badge = f'<span style="background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.35); color: #F59E0B; padding: 0.2rem 0.55rem; border-radius: 4px; font-family: monospace; font-size: 0.68rem; font-weight: 700;">⚡ {diss_types[0]}</span>'
        else:
            subtext_badge = '<span style="background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.35); color: #10B981; padding: 0.2rem 0.55rem; border-radius: 4px; font-family: monospace; font-size: 0.68rem;">✓ ALIGNED</span>'

        seg_htmls = []
        for s in ch_segs:
            seg_start = float(s.get("start", 0.0))
            ts_label = format_timestamp(seg_start)
            s_em = str(s.get("emotion", "neutral"))
            s_conf = float(s.get("confidence", 0.5))
            pill_html = get_emotion_pill_html(s_em, s_conf)
            energy_pct = int(round(float(s.get("vocal_energy", 0.35)) * 100))
            diss = str(s.get("dissonance_type", "ALIGNED"))
            s_spk = s.get("speaker", "SPEAKER 01")
            em_color = EMOTION_COLORS.get(s_em.lower(), accent_hex)
            clean_txt = str(s.get("text") or s.get("transcript") or s.get("sentence") or "").strip()

            seg_diss_badge = ""
            if diss != "ALIGNED":
                seg_diss_badge = f'<span style="background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.35); color: #F59E0B; font-family: monospace; font-size: 0.65rem; padding: 0.15rem 0.45rem; border-radius: 4px; font-weight: 700;">⚡ {diss}</span>'

            seg_htmls.append(
                f'<div class="chapter-seg-block speaker-utterance" data-speaker="{s_spk}" data-confidence="{s_conf:.2f}" data-tone="{s_em.upper()}">'
                f'<div class="speaker-hover-tooltip">{SVG_MIC} {s_spk} • ACTIVE VOICE</div>'
                f'<div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.45rem; margin-bottom: 0.4rem;">'
                f'<div style="display: flex; align-items: center; gap: 0.45rem; flex-wrap: wrap;">'
                f'<span class="timestamp-badge" style="cursor: pointer;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({seg_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({seg_start});}}">▶ [{ts_label}]</span>'
                f'<span style="font-family: monospace; font-size: 0.72rem; font-weight: 700; color: var(--color-c); background: var(--color-c-glow); padding: 0.15rem 0.45rem; border-radius: 4px;">{s_spk}</span>'
                f'{pill_html}'
                f'<span style="font-family: monospace; font-size: 0.65rem; color: var(--text-muted); padding: 0.15rem 0.4rem; background: rgba(255,255,255,0.03); border-radius: 4px;">ENERGY: {energy_pct}%</span>'
                f'{seg_diss_badge}'
                f'</div>'
                f'<button class="play-chapter-btn" style="padding: 0.15rem 0.55rem; font-size: 0.68rem;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({seg_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({seg_start});}}">▶ JUMP</button>'
                f'</div>'
                f'<div style="font-size: 1.02rem; line-height: 1.7; color: var(--text-primary);">{clean_txt}</div>'
                f'<div class="speaker-pinned-bar">'
                f'<div style="font-family: \'SF Mono\', monospace; font-size: 0.74rem; font-weight: 700; color: var(--text-primary); display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap;">'
                f'<span>{SVG_MIC} SPOKEN BY: <strong style="color: var(--color-c);">{s_spk}</strong></span>'
                f'<span style="color: var(--text-muted);">|</span>'
                f'<span>TONE: <strong style="color: {em_color};">{s_em.upper()}</strong></span>'
                f'<span style="color: var(--text-muted);">|</span>'
                f'<span>TIMESTAMP: [{ts_label}]</span>'
                f'</div>'
                f'<button class="play-chapter-btn" style="padding: 0.25rem 0.75rem; font-size: 0.72rem;" onclick="event.stopPropagation();if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({seg_start});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({seg_start});}}">▶ JUMP TO AUDIO</button>'
                f'</div>'
                f'</div>'
            )

        summary_html = f'<div style="font-size: 1.05rem; line-height: 1.75; color: var(--text-primary); margin-bottom: 1.15rem; font-style: italic; opacity: 0.92;">{c_summary}</div>' if c_summary else ""

        st.markdown(
            f"""<div class="chapter-note-section" id="chapter-{idx}">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.75rem; margin-bottom: 0.85rem; border-bottom: 1px solid var(--color-b-border); padding-bottom: 0.75rem;">
                    <div>
                        <h2 class="chapter-note-heading">Chapter {idx:02d} — {c_title}</h2>
                        <div style="display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; margin-top: 0.35rem;">
                            <span class="timestamp-badge">[{s_str} – {e_str}]</span>
                            <span class="mono-stamp" style="font-size: 0.68rem;">{wpm} WPM</span>
                            {em_pill}
                            {subtext_badge}
                        </div>
                    </div>
                    <button class="play-chapter-btn" style="padding: 0.35rem 0.85rem; font-size: 0.74rem;" onclick="if(window.parent&&typeof window.parent.__SWARAM_SEEK__===\'function\'){{window.parent.__SWARAM_SEEK__({s_sec});}}else if(typeof window.__SWARAM_SEEK__===\'function\'){{window.__SWARAM_SEEK__({s_sec});}}">
                        ▶ PLAY CHAPTER
                    </button>
                </div>
                {summary_html}
                <div style="display: flex; flex-direction: column; gap: 0.5rem;">
                    {''.join(seg_htmls)}
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

    # -------------------------------------------------------------------------
    # 4. VISUAL CONCEPT MAP & VOCAL ANALYTICS & EXPORT BAR
    # -------------------------------------------------------------------------
    st.markdown(
        f"""<div class="fullscreen-module-card" id="module-concept-analytics" style="margin-top: 36px; padding: 24px 28px;">
            <div class="fullscreen-module-header"><span class="module-icon-badge">{SVG_ACTIVITY}</span> 📊 CONCEPT GRAPH & VOCAL ANALYTICS</div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(render_concept_network_svg(data, accent_hex), unsafe_allow_html=True)
    st.markdown('<div style="height: 1.25rem;"></div>', unsafe_allow_html=True)

    if transcript:
        import altair as alt
        import pandas as pd

        chart_data = []
        for i, s in enumerate(transcript):
            chart_data.append({
                "Index": i + 1,
                "Time (s)": round(float(s.get("start", 0.0)), 1),
                "Timestamp": format_timestamp(float(s.get("start", 0.0))),
                "Vocal Energy (%)": round(float(s.get("vocal_energy", 0.35)) * 100, 1),
                "Emotion": str(s.get("emotion", "neutral")).upper(),
                "Confidence (%)": round(float(s.get("confidence", 0.5)) * 100, 1),
                "Text": str(s.get("text", ""))[:120],
            })
        df = pd.DataFrame(chart_data)

        energy_bars = alt.Chart(df).mark_bar(opacity=0.7, color=accent_hex, cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
            x=alt.X("Index:O", title="Segment Sequence #", axis=alt.Axis(labelAngle=0, labelColor="#94A3B8", titleColor="#CBD5E1")),
            y=alt.Y("Vocal Energy (%):Q", title="Normalized Acoustic Energy (%)", scale=alt.Scale(domain=[0, 100]), axis=alt.Axis(labelColor="#94A3B8", titleColor="#CBD5E1")),
            tooltip=["Timestamp:N", "Emotion:N", "Confidence (%):Q", "Vocal Energy (%):Q", "Text:N"],
        ).properties(height=260)

        trend_line = alt.Chart(df).mark_line(color=accent_hex, strokeWidth=2.5, interpolate="monotone").encode(
            x="Index:O",
            y="Vocal Energy (%):Q",
        )

        combined_chart = (energy_bars + trend_line).configure_view(
            strokeWidth=0,
            fill="transparent",
        ).configure_legend(
            labelFontSize=11,
            titleFontSize=12,
        )

        st.altair_chart(combined_chart, use_container_width=True)

        tone_dist = tone.get("emotion_distribution", {})
        if tone_dist:
            dist_data = [{"Emotion": k.upper(), "Frequency (%)": round(v * 100, 1)} for k, v in tone_dist.items()]
            dist_df = pd.DataFrame(dist_data)
            dist_chart = alt.Chart(dist_df).mark_bar(color=accent_hex, cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(
                y=alt.Y("Emotion:N", title=None, sort="-x", axis=alt.Axis(labelColor="#CBD5E1")),
                x=alt.X("Frequency (%):Q", title="% of Audio Duration", scale=alt.Scale(domain=[0, 100]), axis=alt.Axis(labelColor="#94A3B8", titleColor="#CBD5E1")),
                tooltip=["Emotion:N", "Frequency (%):Q"],
            ).properties(
                height=115,
                padding={"top": 12, "bottom": 28, "left": 10, "right": 16},
            ).configure_view(strokeWidth=0, fill="transparent")
            st.altair_chart(dist_chart, use_container_width=True)

    # Structured Pacing & Subtext Matrix expander
    if chapters:
        rows_html = []
        for ch in chapters:
            c_id = ch.get("id", "")
            s_ts = format_timestamp(float(ch.get("start", 0.0)))
            e_ts = format_timestamp(float(ch.get("end", 0.0)))
            c_title = ch.get("title", "Untitled Chapter")
            c_summary = ch.get("text", "")
            ch_dur = max(0.1, float(ch.get("end", 0.0)) - float(ch.get("start", 0.0)))
            words = len(c_summary.split())
            wpm = int(round((words / ch_dur) * 60))
            em = ch.get("emotion", "neutral")
            conf = float(ch.get("confidence", 0.5))
            em_pill = get_emotion_pill_html(em, conf)

            ch_segs = ch.get("segments", [])
            diss_types = [str(s.get("dissonance_type", "ALIGNED")) for s in ch_segs if str(s.get("dissonance_type", "ALIGNED")) != "ALIGNED"]
            if diss_types:
                subtext_badge = f'<span style="background: rgba(245, 158, 11, 0.12); border: 1px solid rgba(245, 158, 11, 0.35); color: #F59E0B; padding: 0.2rem 0.5rem; border-radius: 4px; font-family: monospace; font-size: 0.72rem; font-weight: 700;">⚡ {diss_types[0]}</span>'
            else:
                subtext_badge = '<span style="background: rgba(16, 185, 129, 0.12); border: 1px solid rgba(16, 185, 129, 0.35); color: #10B981; padding: 0.2rem 0.5rem; border-radius: 4px; font-family: monospace; font-size: 0.72rem;">✓ ALIGNED</span>'

            rows_html.append(
                f"<tr>"
                f"<td style='font-family: monospace; font-weight: 700;'>{c_id}</td>"
                f"<td style='font-family: monospace; white-space: nowrap;'><span class='timestamp-badge'>{s_ts} → {e_ts}</span></td>"
                f"<td style='font-weight: 600; color: #FFFFFF;'>{c_title}</td>"
                f"<td style='color: #D1D5DB;'>{c_summary}</td>"
                f"<td style='font-family: monospace; font-weight: 600;'>{wpm} WPM</td>"
                f"<td>{em_pill}</td>"
                f"<td>{subtext_badge}</td>"
                f"</tr>"
            )

        with st.expander("📋 EXPAND STRUCTURED PACING & SUBTEXT MATRIX TABLE", expanded=False):
            st.markdown(
                f"""<table class="pacing-matrix-table">
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Time Window</th>
                        <th>Topic Heading</th>
                        <th>Summary Notes</th>
                        <th>Cadence</th>
                        <th>Dominant Tone</th>
                        <th>Subtext Status</th>
                    </tr>
                </thead>
                <tbody>
                    {"".join(rows_html)}
                </tbody>
                </table>""",
                unsafe_allow_html=True,
            )

    st.markdown('</div>', unsafe_allow_html=True)

    # Standalone Export Bar
    st.markdown('<div style="margin-top: 24px; margin-bottom: 72px;">', unsafe_allow_html=True)
    render_export_buttons(data, audio_name)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Floating Quick-Jump Icon Dock
    dock_html = f"""
    <div class="swaram-floating-dock">
        <a href="#executive-summary" class="floating-icon-btn" title="Executive Summary">{SVG_BOOK_OPEN}<span>Summary</span></a>
        <a href="#chapter-1" class="floating-icon-btn" title="Chapter Notes">{SVG_TABLE}<span>Chapters</span></a>
        <a href="#module-concept-analytics" class="floating-icon-btn" title="Concept & Vocal Analytics">{SVG_ACTIVITY}<span>Analytics</span></a>
        <a href="#top" class="floating-icon-btn" title="Scroll to Top" onclick="event.preventDefault();if(window.parent){{window.parent.scrollTo({{top: 0, behavior: 'smooth'}});}}else{{window.scrollTo({{top: 0, behavior: 'smooth'}});}}">{SVG_ARROW_UP}<span>↑ TOP</span></a>
    </div>
    """
    st.markdown(dock_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Inject interactive speaker click & sync handler + smooth scroll dock handlers
    st.components.v1.html(
        """
        <script>
        (function() {
            function setupInteractions() {
                var doc = window.parent.document;
                if (!doc) return;

                // 1. Speaker utterance interactions
                var utterances = doc.querySelectorAll('.speaker-utterance');
                utterances.forEach(function(el) {
                    if (el.dataset.speakerBound === 'true') return;
                    el.dataset.speakerBound = 'true';
                    el.addEventListener('click', function(e) {
                        if (e.target.closest('button') || e.target.closest('a') || e.target.closest('input')) return;
                        var bar = el.querySelector('.speaker-pinned-bar');
                        if (!bar) return;
                        var isOpen = bar.style.display === 'flex';
                        var targetSpk = el.getAttribute('data-speaker');

                        if (isOpen) {
                            bar.style.display = 'none';
                            doc.querySelectorAll('.speaker-utterance').forEach(function(other) {
                                other.classList.remove('speaker-linked-highlight');
                            });
                        } else {
                            bar.style.display = 'flex';
                            doc.querySelectorAll('.speaker-utterance').forEach(function(other) {
                                if (other.getAttribute('data-speaker') === targetSpk) {
                                    other.classList.add('speaker-linked-highlight');
                                } else {
                                    other.classList.remove('speaker-linked-highlight');
                                }
                            });
                        }
                    });
                });

                // 2. Floating dock smooth scroll binding
                var dockLinks = doc.querySelectorAll('.swaram-floating-dock a.floating-icon-btn');
                dockLinks.forEach(function(link) {
                    if (link.dataset.dockBound === 'true') return;
                    link.dataset.dockBound = 'true';
                    link.addEventListener('click', function(e) {
                        var href = link.getAttribute('href');
                        if (!href || !href.startsWith('#')) return;
                        e.preventDefault();
                        if (href === '#top') {
                            window.parent.scrollTo({ top: 0, behavior: 'smooth' });
                        } else {
                            var targetId = href.substring(1);
                            var targetEl = doc.getElementById(targetId);
                            if (targetEl) {
                                targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
                            }
                        }
                    });
                });
            }

            setupInteractions();
            setTimeout(setupInteractions, 300);
            setTimeout(setupInteractions, 1000);
        })();
        </script>
        """,
        height=0,
        width=0,
    )

