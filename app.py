"""
SWARAM // AI AUDIO COGNITION DASHBOARD
Streamlit application implementing SonarGrid HTML5 Canvas engine & Midnight Terminal Aesthetic.
"""

import json
import os
import tempfile
from typing import Any, Dict, List, Optional
import streamlit as st
import streamlit.components.v1 as components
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
    page_title="SWARAM // Signals, not noise.",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -----------------------------------------------------------------------------
# DESIGN SYSTEM: Midnight Terminal & SonarGrid Glass CSS
# -----------------------------------------------------------------------------
TERMINAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600&family=Inter:wght@300;400;500;600;700&display=swap');

/* Canvas & Global Reset */
html, body {
    background-color: #090909 !important;
    color: #F7F9FA !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow-x: hidden !important;
}

[data-testid="stAppViewContainer"], [data-testid="stApp"], .main {
    background-color: transparent !important;
}

.main .block-container {
    position: relative !important;
    z-index: 1 !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1200px !important;
}

/* Hide Streamlit Component Iframe footprint */
div[data-testid="stCustomComponentV1"],
iframe[title="streamlit.components.v1.html"] {
    position: absolute !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    border: none !important;
    pointer-events: none !important;
}

[data-testid="stHeader"] {
    background-color: transparent !important;
}

/* Hairline borders & Translucent Surfaces */
.stMarkdown, div[data-testid="stVerticalBlock"] > div {
    color: #F7F9FA;
}

/* Sonar Grid Editorial Hero Banner */
.sonar-hero-container {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 2.5rem 1rem 2rem 1rem;
    margin-bottom: 1.5rem;
}

.sonar-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.74rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.28);
    padding: 0.35rem 0.85rem;
    border-radius: 9999px;
    margin-bottom: 1.15rem;
    box-shadow: 0 0 16px rgba(99, 102, 241, 0.12);
}

.sonar-badge-dot {
    color: #6366F1;
    font-size: 0.65rem;
    animation: sonar-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes sonar-pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.35; transform: scale(0.85); }
}

.sonar-hero-headline {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 3.25rem;
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.15;
    color: #F7F9FA;
    margin: 0 0 0.85rem 0;
}

.sonar-hero-subline {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 1.05rem;
    font-weight: 400;
    line-height: 1.6;
    color: #9CA3AF;
    max-width: 620px;
    margin: 0 auto;
}

/* Translucent Dark Glass Surface Containers */
.terminal-card,
.chapter-card,
.telemetry-card,
.metric-tile,
.transcript-card,
[data-testid="stExpander"],
[data-testid="stFileUploader"] section,
div[data-testid="stFileUploadDropzone"] {
    background: rgba(9, 9, 9, 0.78) !important;
    backdrop-filter: blur(8px) !important;
    -webkit-backdrop-filter: blur(8px) !important;
    border: 1px solid rgba(247, 249, 250, 0.12) !important;
    border-radius: 4px;
}

.terminal-card,
.chapter-card {
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.terminal-card:hover,
.chapter-card:hover,
.telemetry-card:hover,
.metric-tile:hover,
[data-testid="stFileUploader"] section:hover,
div[data-testid="stFileUploadDropzone"]:hover {
    border-color: rgba(99, 102, 241, 0.45) !important;
    box-shadow: 0 0 16px rgba(99, 102, 241, 0.08) !important;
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
    color: #818CF8;
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.35);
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
.metric-tile, .telemetry-card {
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

.hero-sub {
    font-family: 'Fira Code', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9CA3AF;
}

/* Custom Button Styling */
button[kind="primary"], div.stButton > button:first-child {
    background-color: #4F46E5 !important;
    color: #F7F9FA !important;
    border: 1px solid #6366F1 !important;
    border-radius: 3px !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.8rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    padding: 0.55rem 1.2rem !important;
    box-shadow: 0 0 14px rgba(99, 102, 241, 0.35) !important;
    transition: all 0.15s ease !important;
}

button[kind="primary"]:hover, div.stButton > button:first-child:hover {
    background-color: #6366F1 !important;
    border-color: #818CF8 !important;
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.55) !important;
}

/* Secondary Button Styling */
div.stButton > button[kind="secondary"] {
    background-color: rgba(9, 9, 9, 0.78) !important;
    backdrop-filter: blur(8px) !important;
    color: #D1D5DB !important;
    border: 1px solid rgba(247, 249, 250, 0.14) !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.78rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    border-radius: 3px !important;
}

div.stButton > button[kind="secondary"]:hover {
    border-color: rgba(99, 102, 241, 0.4) !important;
    color: #F7F9FA !important;
}

/* Expander styling */
[data-testid="stExpander"] summary {
    font-family: 'Fira Code', monospace !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #9CA3AF !important;
}

/* TextInput styling */
div[data-testid="stTextInput"] input {
    background-color: rgba(9, 9, 9, 0.78) !important;
    backdrop-filter: blur(8px) !important;
    -webkit-backdrop-filter: blur(8px) !important;
    border: 1px solid rgba(247, 249, 250, 0.14) !important;
    color: #F7F9FA !important;
    font-family: 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 3px !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #6366F1 !important;
    box-shadow: 0 0 10px rgba(99, 102, 241, 0.35) !important;
}

/* Audio Player */
audio {
    width: 100% !important;
    border-radius: 4px !important;
    background: rgba(9, 9, 9, 0.78) !important;
}

/* Responsiveness */
@media (max-width: 768px) {
    .sonar-hero-headline {
        font-size: 2.25rem;
    }
    .sonar-hero-subline {
        font-size: 0.95rem;
    }
}
</style>
"""

st.markdown(TERMINAL_CSS, unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# SONAR GRID HTML5 CANVAS ENGINE INJECTION
# -----------------------------------------------------------------------------
SONAR_GRID_HTML = r"""
<script>
(function() {
    function initSonarGrid() {
        var win, doc;
        try {
            win = window.parent || window;
            doc = win.document || document;
        } catch (e) {
            win = window;
            doc = window.document;
        }

        if (!doc || !doc.body) {
            setTimeout(initSonarGrid, 40);
            return;
        }

        // 1. Cleanup existing engine & listeners if already running
        if (win.__SWARAM_SONAR_CLEANUP__) {
            try {
                win.__SWARAM_SONAR_CLEANUP__();
            } catch (err) {
                console.warn("[SonarGrid] Cleanup previous instance warning:", err);
            }
        }

        var staleCanvas = doc.getElementById("swaram-sonar-canvas");
        if (staleCanvas) {
            staleCanvas.remove();
        }

        // 2. Mount full-viewport canvas onto window.parent.document.body
        var canvas = doc.createElement("canvas");
        canvas.id = "swaram-sonar-canvas";
        canvas.style.position = "fixed";
        canvas.style.inset = "0";
        canvas.style.width = "100vw";
        canvas.style.height = "100vh";
        canvas.style.zIndex = "0";
        canvas.style.pointerEvents = "none";
        doc.body.prepend(canvas);

        var ctx = canvas.getContext("2d");
        if (!ctx) return;

        // 3. Exact 21st.dev SonarGrid Parameters
        var spacing = 26;
        var dotRadius = 1.4;
        var baseOpacity = 0.28;
        var color = "#6366F1";
        var pingEvery = 2.4;
        var speed = 260;
        var ringWidth = 90;
        var amplitude = 2.2;
        var interactive = true;
        var maxRings = 6;
        var seedPing = true;
        var pingArea = [0.15, 0.2, 0.85, 0.8];

        function hexToRgb(hex) {
            var m = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
            return m ? {
                r: parseInt(m[1], 16),
                g: parseInt(m[2], 16),
                b: parseInt(m[3], 16)
            } : { r: 99, g: 102, b: 241 };
        }
        var rgb = hexToRgb(color);

        var width = win.innerWidth || 1920;
        var height = win.innerHeight || 1080;
        var dots = [];

        function resize() {
            width = win.innerWidth || 1920;
            height = win.innerHeight || 1080;
            var dpr = win.devicePixelRatio || 1;
            canvas.width = Math.floor(width * dpr);
            canvas.height = Math.floor(height * dpr);
            canvas.style.width = width + "px";
            canvas.style.height = height + "px";
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.scale(dpr, dpr);

            dots = [];
            var startX = (width % spacing) / 2;
            var startY = (height % spacing) / 2;
            for (var x = startX; x < width; x += spacing) {
                for (var y = startY; y < height; y += spacing) {
                    dots.push({ x: x, y: y });
                }
            }
        }
        resize();

        // 4. Rings & Physics
        var rings = [];

        function addRing(x, y, initialRadius) {
            if (initialRadius === undefined) initialRadius = 0;
            if (rings.length >= maxRings) {
                rings.shift();
            }
            var maxRadius = Math.max(
                Math.hypot(x, y),
                Math.hypot(width - x, y),
                Math.hypot(x, height - y),
                Math.hypot(width - x, height - y)
            ) + ringWidth;

            var fade = initialRadius > 0 ? Math.max(0, 1 - initialRadius / maxRadius) : 1;
            rings.push({
                x: x,
                y: y,
                radius: initialRadius,
                maxRadius: maxRadius,
                fade: fade
            });
        }

        // Seed one initial ring mid-expansion on first paint
        if (seedPing) {
            var seedX = width * 0.5;
            var seedY = height * 0.45;
            var seedMax = Math.max(
                Math.hypot(seedX, seedY),
                Math.hypot(width - seedX, seedY),
                Math.hypot(seedX, height - seedY),
                Math.hypot(width - seedX, height - seedY)
            ) + ringWidth;
            var seedRadius = Math.min(Math.min(width, height) * 0.35, seedMax * 0.35);
            addRing(seedX, seedY, seedRadius);
        }

        // 5. Two-Pass Render Engine
        var lastTime = performance.now();
        var pingAccumulator = 0;
        var rafId = null;

        function render(now) {
            rafId = requestAnimationFrame(render);

            var dt = Math.min((now - lastTime) / 1000, 0.1);
            lastTime = now;

            // Auto-ping timer
            pingAccumulator += dt;
            if (pingAccumulator >= pingEvery) {
                pingAccumulator = 0;
                if (rings.length < maxRings) {
                    var minX = pingArea[0] * width;
                    var maxX = pingArea[2] * width;
                    var minY = pingArea[1] * height;
                    var maxY = pingArea[3] * height;
                    var px = minX + Math.random() * (maxX - minX);
                    var py = minY + Math.random() * (maxY - minY);
                    addRing(px, py);
                }
            }

            // Update rings
            for (var i = rings.length - 1; i >= 0; i--) {
                var r = rings[i];
                r.radius += speed * dt;
                r.fade = Math.max(0, 1 - r.radius / r.maxRadius);
                if (r.radius - ringWidth > r.maxRadius || r.fade <= 0) {
                    rings.splice(i, 1);
                }
            }

            ctx.clearRect(0, 0, width, height);

            // Pass 1: Batch all resting dots (energy < 0.01) into a single beginPath / fill pass
            ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + baseOpacity + ")";
            ctx.beginPath();
            var activeDots = [];
            var numRings = rings.length;

            for (var j = 0; j < dots.length; j++) {
                var dot = dots[j];
                var energy = 0;

                for (var k = 0; k < numRings; k++) {
                    var ring = rings[k];
                    var dx = dot.x - ring.x;
                    var dy = dot.y - ring.y;
                    var maxReach = ring.radius + ringWidth;
                    if (Math.abs(dx) > maxReach || Math.abs(dy) > maxReach) continue;

                    var d = Math.hypot(dx, dy);
                    var diff = Math.abs(d - ring.radius);
                    if (diff < ringWidth) {
                        var t = 1 - diff / ringWidth;
                        var val = t * t * (3 - 2 * t) * ring.fade;
                        if (val > energy) {
                            energy = val;
                        }
                    }
                }

                if (energy < 0.01) {
                    ctx.moveTo(dot.x + dotRadius, dot.y);
                    ctx.arc(dot.x, dot.y, dotRadius, 0, Math.PI * 2);
                } else {
                    activeDots.push({ x: dot.x, y: dot.y, energy: energy });
                }
            }
            ctx.fill();

            // Pass 2: Render active wavefront dots with smoothstep scaling and opacity
            for (var m = 0; m < activeDots.length; m++) {
                var ad = activeDots[m];
                var curRadius = dotRadius * (1 + amplitude * ad.energy);
                var curOpacity = baseOpacity + (1 - baseOpacity) * ad.energy;
                ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + curOpacity + ")";
                ctx.beginPath();
                ctx.arc(ad.x, ad.y, curRadius, 0, Math.PI * 2);
                ctx.fill();
            }
        }

        // 6. Lifecycle & Events
        function handlePointerDown(e) {
            if (!interactive) return;
            addRing(e.clientX, e.clientY);
        }
        doc.addEventListener("pointerdown", handlePointerDown, { passive: true });

        var resizeObserver = null;
        if (typeof win.ResizeObserver !== "undefined") {
            resizeObserver = new win.ResizeObserver(function() {
                resize();
            });
            try {
                resizeObserver.observe(doc.body);
            } catch (err) {}
        }
        win.addEventListener("resize", resize);

        var motionQuery = typeof win.matchMedia === "function" ? win.matchMedia("(prefers-reduced-motion: reduce)") : null;

        function handleReducedMotion() {
            if (motionQuery && motionQuery.matches) {
                if (rafId) {
                    cancelAnimationFrame(rafId);
                    rafId = null;
                }
                ctx.clearRect(0, 0, width, height);
                ctx.fillStyle = "rgba(" + rgb.r + ", " + rgb.g + ", " + rgb.b + ", " + baseOpacity + ")";
                ctx.beginPath();
                for (var i = 0; i < dots.length; i++) {
                    ctx.moveTo(dots[i].x + dotRadius, dots[i].y);
                    ctx.arc(dots[i].x, dots[i].y, dotRadius, 0, Math.PI * 2);
                }
                ctx.fill();
            } else {
                lastTime = performance.now();
                if (!rafId) {
                    rafId = requestAnimationFrame(render);
                }
            }
        }

        if (motionQuery) {
            if (typeof motionQuery.addEventListener === "function") {
                motionQuery.addEventListener("change", handleReducedMotion);
            } else if (typeof motionQuery.addListener === "function") {
                motionQuery.addListener(handleReducedMotion);
            }
        }

        function handleVisibilityChange() {
            if (doc.hidden) {
                if (rafId) {
                    cancelAnimationFrame(rafId);
                    rafId = null;
                }
            } else {
                lastTime = performance.now();
                if (!rafId && (!motionQuery || !motionQuery.matches)) {
                    rafId = requestAnimationFrame(render);
                }
            }
        }
        doc.addEventListener("visibilitychange", handleVisibilityChange);

        function cleanup() {
            if (rafId) {
                cancelAnimationFrame(rafId);
                rafId = null;
            }
            doc.removeEventListener("pointerdown", handlePointerDown);
            doc.removeEventListener("visibilitychange", handleVisibilityChange);
            win.removeEventListener("resize", resize);
            if (resizeObserver) {
                try {
                    resizeObserver.disconnect();
                } catch (err) {}
                resizeObserver = null;
            }
            if (motionQuery) {
                if (typeof motionQuery.removeEventListener === "function") {
                    motionQuery.removeEventListener("change", handleReducedMotion);
                } else if (typeof motionQuery.removeListener === "function") {
                    motionQuery.removeListener(handleReducedMotion);
                }
            }
            var el = doc.getElementById("swaram-sonar-canvas");
            if (el) {
                el.remove();
            }
        }

        win.__SWARAM_SONAR_CLEANUP__ = cleanup;
        win.addEventListener("unload", cleanup);

        if (!motionQuery || !motionQuery.matches) {
            rafId = requestAnimationFrame(render);
        } else {
            handleReducedMotion();
        }
    }

    initSonarGrid();
})();
</script>
"""

components.html(SONAR_GRID_HTML, height=0, width=0)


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
# APPLICATION HEADER: SONAR GRID EDITORIAL HERO
# -----------------------------------------------------------------------------
st.markdown(
    """<div class="sonar-hero-container">
    <div class="sonar-badge"><span class="sonar-badge-dot">●</span> SWARAM // LOCAL-FIRST AUDIO COGNITION</div>
    <h1 class="sonar-hero-headline">Signals, not noise.</h1>
    <p class="sonar-hero-subline">Every segment is a semantic signal from your audio stream. Upload a podcast or tap anywhere to send a sonar ping.</p>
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
            f'<div class="metric-tile telemetry-card"><div class="metric-label">DURATION</div><div class="metric-val">{metadata.get("duration_seconds", 0)}s</div></div>',
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f'<div class="metric-tile telemetry-card"><div class="metric-label">SAMPLE RATE</div><div class="metric-val">{metadata.get("sample_rate", 0)} HZ</div></div>',
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f'<div class="metric-tile telemetry-card"><div class="metric-label">CHANNELS</div><div class="metric-val">{metadata.get("channels", 1)} (MONO)</div></div>',
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f'<div class="metric-tile telemetry-card"><div class="metric-label">DOMINANT TONE</div><div class="metric-val" style="color: #818CF8;">{tone.get("dominant_emotion", "NEUTRAL").upper()}</div></div>',
            unsafe_allow_html=True,
        )
    with m5:
        st.markdown(
            f'<div class="metric-tile telemetry-card"><div class="metric-label">AVG CONFIDENCE</div><div class="metric-val">{tone.get("average_confidence", 0)*100:.1f}%</div></div>',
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
                '<div class="terminal-card chapter-card">'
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
                            f'<span class="mono-stamp" style="margin-right: 0.4rem; color: #818CF8;">{seg_em} ({seg_cf})</span>'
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
                    f'<span class="mono-stamp" style="font-size: 0.68rem; color: #818CF8;">{em_tag}</span>'
                    '</div>'
                    f'<div style="color: #D1D5DB; font-size: 0.88rem; line-height: 1.45;">{s.get("text", "")}</div>'
                    '</div>'
                )
                box_items.append(item_html)

        inner_content = "".join(box_items)
        transcript_box_html = (
            '<div class="transcript-card" style="padding: 1rem; max-height: 480px; overflow-y: auto;">'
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
