"""
SWARAM // Interactive Click-to-Seek Audio Deck Module.
Embeds custom HTML5 audio player with WebAudio decoded waveform canvas,
chapter tick marks, keyboard shortcuts, and global window.parent.__SWARAM_SEEK__ sync.
"""

import base64
import json
import os
from typing import Any, Dict, List, Optional
import streamlit as st
import streamlit.components.v1 as components


def get_audio_data_uri(audio_path: str) -> str:
    """Read an audio file from disk and format it as a base64 Data URI."""
    ext = os.path.splitext(audio_path)[1].lstrip(".").lower()
    mime_types = {
        "wav": "audio/wav",
        "mp3": "audio/mpeg",
        "m4a": "audio/mp4",
        "ogg": "audio/ogg",
        "flac": "audio/flac",
    }
    mime = mime_types.get(ext, "audio/wav")

    with open(audio_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


def render_audio_player(
    audio_path: str,
    audio_name: Optional[str] = None,
    chapters: Optional[List[Dict[str, Any]]] = None,
    accent_color: str = "#6366F1",
    surface_color: str = "#131622",
    border_color: str = "#1F2437",
) -> None:
    """
    Render a tactile, glassmorphic HTML5 audio player deck featuring:
    - 120-bar WebAudio amplitude waveform with live played/unplayed progress fill.
    - Subtle chapter boundary tick indicators.
    - Click-anywhere-on-waveform seeking.
    - Keyboard shortcuts: Space (Play/Pause), Left Arrow (-5s), Right Arrow (+5s).
    - Global window.parent.__SWARAM_SEEK__(seconds) sync for chapter and signal cards.
    """
    if not os.path.exists(audio_path):
        st.warning(f"Audio file '{audio_path}' not found on disk.")
        return

    name = (audio_name or os.path.basename(audio_path)).upper()
    data_uri = get_audio_data_uri(audio_path)

    # Serialize chapter timestamps safely
    chapter_ticks = [
        {"start": float(ch.get("start", 0)), "title": str(ch.get("title", ""))}
        for ch in (chapters or [])
    ]
    chapters_json = json.dumps(chapter_ticks)

    deck_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
        user-select: none;
    }}

    body {{
        background: transparent;
        color: #F7F9FA;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        overflow: hidden;
    }}

    .player-deck {{
        background: {surface_color};
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid {border_color};
        border-radius: 16px;
        overflow: hidden;
        padding: 0.55rem 1.15rem;
        display: flex;
        flex-direction: column;
        gap: 0.35rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.22);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    .player-deck:hover {{
        border-color: {accent_color};
        box-shadow: 0 10px 36px rgba(0, 0, 0, 0.6);
    }}

    /* Top Metadata Bar */
    .deck-top {{
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}

    .source-pill {{
        font-family: 'Fira Code', monospace;
        font-size: 0.72rem;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: #C7D2FE;
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid {border_color};
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
    }}

    .source-dot {{
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: {accent_color};
        box-shadow: 0 0 8px {accent_color};
    }}

    .time-readout {{
        font-family: 'Fira Code', monospace;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        color: #A5B4FC;
    }}

    .time-current {{
        color: #FFFFFF;
    }}

    /* Waveform Canvas Area */
    .waveform-wrapper {{
        position: relative;
        width: 100%;
        height: 42px;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid {border_color};
        border-radius: 6px;
        cursor: pointer;
        overflow: hidden;
    }}

    #waveform-canvas {{
        width: 100%;
        height: 100%;
        display: block;
    }}

    /* Controls Bottom Row */
    .deck-bottom {{
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}

    .controls-left {{
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }}

    .deck-btn {{
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid {border_color};
        color: #F7F9FA;
        border-radius: 6px;
        font-family: 'Fira Code', monospace;
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.3rem 0.6rem;
        cursor: pointer;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        transition: all 0.18s ease;
    }}

    .deck-btn:hover {{
        background: rgba(255, 255, 255, 0.1);
        border-color: {accent_color};
        color: #FFFFFF;
        box-shadow: 0 0 12px {accent_color}55;
        transform: translateY(-1px);
    }}

    .deck-btn:active {{
        transform: scale(0.96);
    }}

    .play-btn {{
        background: {accent_color};
        border: 1px solid rgba(255, 255, 255, 0.28);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.3), 0 4px 16px {accent_color}66;
        padding: 0.35rem 1rem;
        font-size: 0.78rem;
    }}

    .play-btn:hover {{
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.4), 0 6px 20px {accent_color}88;
        filter: brightness(1.1);
    }}

    .hotkey-hint {{
        font-family: 'Fira Code', monospace;
        font-size: 0.66rem;
        color: #6B7280;
        letter-spacing: 0.06em;
    }}

    .rate-selector {{
        display: flex;
        align-items: center;
        gap: 0.2rem;
        background: rgba(255, 255, 255, 0.03);
        padding: 0.12rem;
        border-radius: 6px;
        border: 1px solid {border_color};
    }}

    .rate-btn {{
        background: transparent;
        border: none;
        color: #9CA3AF;
        font-family: 'Fira Code', monospace;
        font-size: 0.66rem;
        padding: 0.2rem 0.4rem;
        border-radius: 4px;
        cursor: pointer;
        transition: all 0.15s ease;
    }}

    .rate-btn.active {{
        background: {accent_color}55;
        color: #FFFFFF;
        font-weight: 600;
        box-shadow: 0 0 8px {accent_color}66;
    }}
    </style>
    </head>
    <body>

    <audio id="swaram-audio" preload="auto">
        <source src="{data_uri}">
    </audio>

    <div class="player-deck">
        <div class="deck-top">
            <div class="source-pill">
                <span class="source-dot"></span>
                <span>SOURCE // {name}</span>
            </div>
            <div class="time-readout">
                <span id="cur-time" class="time-current">00:00.00</span> / <span id="dur-time">00:00.00</span>
            </div>
        </div>

        <div class="waveform-wrapper" id="waveform-box">
            <canvas id="waveform-canvas"></canvas>
        </div>

        <div class="deck-bottom">
            <div class="controls-left">
                <button class="deck-btn play-btn" id="play-btn">▶ PLAY</button>
                <button class="deck-btn" id="rw-btn">« -5S</button>
                <button class="deck-btn" id="ff-btn">+5S »</button>
                <span class="hotkey-hint">[SPACE / ARROWS]</span>
            </div>

            <div class="rate-selector">
                <button class="rate-btn active" data-rate="1.0">1.0X</button>
                <button class="rate-btn" data-rate="1.25">1.25X</button>
                <button class="rate-btn" data-rate="1.5">1.5X</button>
                <button class="rate-btn" data-rate="2.0">2.0X</button>
            </div>
        </div>
    </div>

    <script>
    (function() {{
        var audio = document.getElementById("swaram-audio");
        var playBtn = document.getElementById("play-btn");
        var waveformBox = document.getElementById("waveform-box");
        var canvas = document.getElementById("waveform-canvas");
        var ctx = canvas.getContext("2d");
        var curTime = document.getElementById("cur-time");
        var durTime = document.getElementById("dur-time");
        var rwBtn = document.getElementById("rw-btn");
        var ffBtn = document.getElementById("ff-btn");
        var rateBtns = document.querySelectorAll(".rate-btn");
        var chapters = {chapters_json};

        var waveformBars = [];
        var numBars = 120;

        function fmtTime(sec) {{
            if (isNaN(sec) || sec < 0) sec = 0;
            var m = Math.floor(sec / 60);
            var s = sec % 60;
            var mStr = (m < 10 ? "0" : "") + m;
            var sStr = s.toFixed(2);
            if (s < 10) sStr = "0" + sStr;
            return mStr + ":" + sStr;
        }}

        function resizeCanvas() {{
            if (!canvas) return;
            var dpr = window.devicePixelRatio || 1;
            var rect = waveformBox.getBoundingClientRect();
            canvas.width = Math.floor(rect.width * dpr);
            canvas.height = Math.floor(rect.height * dpr);
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.scale(dpr, dpr);
            drawWaveform();
        }}

        function drawWaveform() {{
            if (!canvas || !ctx) return;
            var rect = waveformBox.getBoundingClientRect();
            var W = rect.width;
            var H = rect.height;
            if (W <= 0 || H <= 0) return;

            ctx.clearRect(0, 0, W, H);

            var barGap = 1.6;
            var totalGaps = (numBars - 1) * barGap;
            var barW = Math.max(1.2, (W - totalGaps) / numBars);
            var centerY = H / 2;

            var cur = audio.currentTime || 0;
            var dur = audio.duration || 1;
            var progress = dur > 0 ? (cur / dur) : 0;

            for (var i = 0; i < numBars; i++) {{
                var barFrac = i / numBars;
                var rawH = (waveformBars[i] || 0.25) * (H * 0.85);
                var x = i * (barW + barGap);
                var y = centerY - (rawH / 2);

                if (barFrac <= progress) {{
                    ctx.fillStyle = "{accent_color}";
                }} else {{
                    ctx.fillStyle = "rgba(255, 255, 255, 0.12)";
                }}

                var radius = Math.min(barW / 2, 2);
                if (ctx.roundRect) {{
                    ctx.beginPath();
                    ctx.roundRect(x, y, barW, rawH, radius);
                    ctx.fill();
                }} else {{
                    ctx.fillRect(x, y, barW, rawH);
                }}
            }}

            // Draw vertical chapter boundary ticks
            if (chapters && chapters.length && dur > 0) {{
                for (var c = 0; c < chapters.length; c++) {{
                    var chStart = chapters[c].start;
                    if (chStart > 0 && chStart < dur) {{
                        var tx = (chStart / dur) * W;
                        ctx.fillStyle = "{accent_color}";
                        ctx.fillRect(tx - 0.5, 2, 1.5, H - 4);
                    }}
                }}
            }}
        }}

        // Decode audio buffer via WebAudio API
        function decodeAudio() {{
            try {{
                var AudioCtx = window.AudioContext || window.webkitAudioContext;
                if (!AudioCtx) {{
                    fallbackBars();
                    return;
                }}
                var actx = new AudioCtx();
                var rawB64 = "{data_uri}".split(",")[1];
                var bin = window.atob(rawB64);
                var bytes = new Uint8Array(bin.length);
                for (var i = 0; i < bin.length; i++) {{
                    bytes[i] = bin.charCodeAt(i);
                }}
                actx.decodeAudioData(bytes.buffer, function(decoded) {{
                    var data = decoded.getChannelData(0);
                    var step = Math.floor(data.length / numBars);
                    var maxP = 0;
                    var peaks = [];
                    for (var b = 0; b < numBars; b++) {{
                        var s = b * step;
                        var e = Math.min(data.length, s + step);
                        var peak = 0;
                        for (var j = s; j < e; j += 4) {{
                            var v = Math.abs(data[j]);
                            if (v > peak) peak = v;
                        }}
                        peaks.push(peak);
                        if (peak > maxP) maxP = peak;
                    }}
                    waveformBars = [];
                    for (var k = 0; k < numBars; k++) {{
                        var scaled = maxP > 0 ? (peaks[k] / maxP) : 0.25;
                        waveformBars.push(Math.max(0.12, Math.min(1.0, scaled)));
                    }}
                    drawWaveform();
                }}, function() {{
                    fallbackBars();
                }});
            }} catch(e) {{
                fallbackBars();
            }}
        }}

        function fallbackBars() {{
            waveformBars = [];
            for (var i = 0; i < numBars; i++) {{
                var v = 0.25 + 0.45 * Math.sin(i * 0.18) * Math.cos(i * 0.08) + 0.2 * Math.sin(i * 0.35);
                waveformBars.push(Math.max(0.14, Math.min(0.95, Math.abs(v))));
            }}
            drawWaveform();
        }}

        decodeAudio();
        window.addEventListener("resize", resizeCanvas);
        setTimeout(resizeCanvas, 50);

        function updateProgress() {{
            var dur = audio.duration || 0;
            var cur = audio.currentTime || 0;
            curTime.textContent = fmtTime(cur);
            if (dur > 0) {{
                durTime.textContent = fmtTime(dur);
            }}
            drawWaveform();
        }}

        audio.addEventListener("timeupdate", updateProgress);
        audio.addEventListener("loadedmetadata", function() {{
            updateProgress();
            resizeCanvas();
        }});

        function togglePlay() {{
            if (audio.paused) {{
                audio.play();
                playBtn.innerHTML = "❚❚ PAUSE";
            }} else {{
                audio.pause();
                playBtn.innerHTML = "▶ PLAY";
            }}
        }}

        playBtn.addEventListener("click", togglePlay);
        audio.addEventListener("play", function() {{ playBtn.innerHTML = "❚❚ PAUSE"; }});
        audio.addEventListener("pause", function() {{ playBtn.innerHTML = "▶ PLAY"; }});

        rwBtn.addEventListener("click", function() {{
            audio.currentTime = Math.max(0, audio.currentTime - 5);
            updateProgress();
        }});

        ffBtn.addEventListener("click", function() {{
            audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + 5);
            updateProgress();
        }});

        // Click-anywhere-on-waveform seeking
        waveformBox.addEventListener("click", function(e) {{
            var rect = waveformBox.getBoundingClientRect();
            var pos = (e.clientX - rect.left) / rect.width;
            if (audio.duration) {{
                audio.currentTime = Math.max(0, Math.min(audio.duration, pos * audio.duration));
                updateProgress();
            }}
        }});

        rateBtns.forEach(function(btn) {{
            btn.addEventListener("click", function() {{
                var rate = parseFloat(btn.getAttribute("data-rate"));
                audio.playbackRate = rate;
                rateBtns.forEach(function(b) {{ b.classList.remove("active"); }});
                btn.classList.add("active");
            }});
        }});

        // Global Sync Seek API
        function seekAndPlay(seconds) {{
            if (!audio) return;
            var s = parseFloat(seconds) || 0;
            audio.currentTime = Math.max(0, Math.min(audio.duration || Infinity, s));
            var p = audio.play();
            if (p !== undefined) {{
                p.catch(function() {{}});
            }}
            playBtn.innerHTML = "❚❚ PAUSE";
            updateProgress();
        }}

        window.__SWARAM_SEEK__ = seekAndPlay;
        window.__SWARAM_TOGGLE_PLAY__ = togglePlay;
        try {{ window.parent.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}
        try {{ window.parent.__SWARAM_TOGGLE_PLAY__ = togglePlay; }} catch(e) {{}}
        try {{ window.top.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}
        try {{ window.top.__SWARAM_TOGGLE_PLAY__ = togglePlay; }} catch(e) {{}}

        window.addEventListener("message", function(ev) {{
            if (ev.data && ev.data.type === "SWARAM_SEEK") {{
                seekAndPlay(ev.data.seconds);
            }} else if (ev.data && ev.data.type === "SWARAM_TOGGLE_PLAY") {{
                togglePlay();
            }}
        }});

        // Workstation Keyboard Shortcuts (Space for Play/Pause, Left/Right for -5s/+5s)
        function handleKey(e) {{
            var active = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
            if (active === "input" || active === "textarea" || (e.target && e.target.isContentEditable) || (e.target && e.target.closest && e.target.closest("input, textarea"))) {{
                return;
            }}
            if (e.code === "Space" || e.key === " " || e.keyCode === 32) {{
                e.preventDefault();
                togglePlay();
            }} else if (e.code === "ArrowLeft" || e.key === "ArrowLeft") {{
                e.preventDefault();
                audio.currentTime = Math.max(0, audio.currentTime - 5);
                updateProgress();
            }} else if (e.code === "ArrowRight" || e.key === "ArrowRight") {{
                e.preventDefault();
                audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + 5);
                updateProgress();
            }}
        }}
        window.addEventListener("keydown", handleKey);
        try {{
            if (window.parent && window.parent.document) {{
                window.parent.document.addEventListener("keydown", handleKey);
            }}
        }} catch(e) {{}}
        try {{
            if (window.top && window.top.document) {{
                window.top.document.addEventListener("keydown", handleKey);
            }}
        }} catch(e) {{}}
    }})();
    </script>
    </body>
    </html>
    """
    components.html(deck_html, height=128)


def render_compact_audio_strip(
    audio_source: Any,
    accent_color: str = "#FACC15",
    surface_color: str = "#151821",
    border_color: str = "#262B38",
) -> None:
    """
    Render a sleek, single-line Compact Studio Audio Strip (height: 54px) for Notes Studio.
    Zero metrics or telemetry. Keeps window.parent.__SWARAM_SEEK__ live and active so
    transcript and quote jumps immediately seek and play without showing full deck.
    """
    if audio_source is None:
        return

    data_uri = ""
    if isinstance(audio_source, bytes):
        encoded = base64.b64encode(audio_source).decode("utf-8")
        data_uri = f"data:audio/wav;base64,{encoded}"
    elif isinstance(audio_source, str) and os.path.exists(audio_source):
        data_uri = get_audio_data_uri(audio_source)
    else:
        return

    strip_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8" />
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@500;700&family=Inter:wght@500;600&display=swap');
    * {{ box-sizing: border-box; margin: 0; padding: 0; user-select: none; }}
    body {{
        background: transparent;
        color: #F8FAFC;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        overflow: hidden;
    }}
    .compact-strip {{
        height: 48px;
        background: {surface_color};
        border: 1px solid {border_color};
        border-radius: 10px;
        display: flex;
        align-items: center;
        padding: 0 16px;
        gap: 12px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.35);
    }}
    .play-btn {{
        background: {accent_color};
        color: #0B0C10;
        font-family: 'Fira Code', monospace;
        font-weight: 700;
        font-size: 0.74rem;
        letter-spacing: 0.08em;
        border-radius: 6px;
        padding: 6px 14px;
        cursor: pointer;
        border: none;
        flex-shrink: 0;
        transition: transform 0.15s ease, filter 0.15s ease;
    }}
    .play-btn:hover {{
        filter: brightness(1.1);
        transform: translateY(-1px);
    }}
    .time-lbl {{
        font-family: 'Fira Code', monospace;
        font-size: 0.72rem;
        color: #94A3B8;
        min-width: 105px;
        flex-shrink: 0;
    }}
    .scrub-track {{
        flex: 1;
        height: 6px;
        background: rgba(255, 255, 255, 0.08);
        border-radius: 3px;
        position: relative;
        cursor: pointer;
    }}
    .scrub-fill {{
        height: 100%;
        width: 0%;
        background: {accent_color};
        border-radius: 3px;
        position: relative;
        pointer-events: none;
    }}
    .scrub-head {{
        position: absolute;
        right: -5px;
        top: -3px;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        background: #FFFFFF;
        box-shadow: 0 0 8px {accent_color};
        pointer-events: none;
    }}
    .skip-btn {{
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid {border_color};
        color: #94A3B8;
        border-radius: 4px;
        padding: 4px 8px;
        font-family: 'Fira Code', monospace;
        font-size: 0.68rem;
        cursor: pointer;
        flex-shrink: 0;
    }}
    .skip-btn:hover {{
        border-color: {accent_color};
        color: #FFFFFF;
    }}
    </style>
    </head>
    <body>
    <div class="compact-strip">
        <audio id="audio" src="{data_uri}" preload="metadata"></audio>
        <button id="playBtn" class="play-btn">▶ PLAY</button>
        <button id="rwBtn" class="skip-btn">-5S</button>
        <button id="ffBtn" class="skip-btn">+5S</button>
        <span id="timeLbl" class="time-lbl">00:00 / 00:00</span>
        <div id="scrubTrack" class="scrub-track">
            <div id="scrubFill" class="scrub-fill">
                <div class="scrub-head"></div>
            </div>
        </div>
    </div>
    <script>
    (function() {{
        var audio = document.getElementById("audio");
        var playBtn = document.getElementById("playBtn");
        var timeLbl = document.getElementById("timeLbl");
        var scrubTrack = document.getElementById("scrubTrack");
        var scrubFill = document.getElementById("scrubFill");
        var rwBtn = document.getElementById("rwBtn");
        var ffBtn = document.getElementById("ffBtn");

        function fmt(s) {{
            if (isNaN(s)) return "00:00";
            var m = Math.floor(s / 60);
            var sec = Math.floor(s % 60);
            return (m < 10 ? "0" : "") + m + ":" + (sec < 10 ? "0" : "") + sec;
        }}

        function updateProgress() {{
            if (!audio.duration) return;
            var pct = (audio.currentTime / audio.duration) * 100;
            scrubFill.style.width = Math.min(100, Math.max(0, pct)) + "%";
            timeLbl.innerText = fmt(audio.currentTime) + " / " + fmt(audio.duration);
        }}

        audio.addEventListener("timeupdate", updateProgress);
        audio.addEventListener("loadedmetadata", updateProgress);
        audio.addEventListener("play", function() {{ playBtn.innerText = "❚❚ PAUSE"; }});
        audio.addEventListener("pause", function() {{ playBtn.innerText = "▶ PLAY"; }});

        function togglePlay() {{
            if (audio.paused) {{
                audio.play();
            }} else {{
                audio.pause();
            }}
        }}

        playBtn.addEventListener("click", togglePlay);
        rwBtn.addEventListener("click", function() {{
            audio.currentTime = Math.max(0, audio.currentTime - 5);
            updateProgress();
        }});
        ffBtn.addEventListener("click", function() {{
            audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + 5);
            updateProgress();
        }});

        scrubTrack.addEventListener("click", function(e) {{
            var rect = scrubTrack.getBoundingClientRect();
            var pos = (e.clientX - rect.left) / rect.width;
            if (audio.duration) {{
                audio.currentTime = Math.max(0, Math.min(audio.duration, pos * audio.duration));
                updateProgress();
            }}
        }});

        function seekAndPlay(seconds) {{
            if (!audio) return;
            var s = parseFloat(seconds) || 0;
            audio.currentTime = Math.max(0, Math.min(audio.duration || Infinity, s));
            var p = audio.play();
            if (p !== undefined) p.catch(function() {{}});
            updateProgress();
        }}

        window.__SWARAM_SEEK__ = seekAndPlay;
        window.__SWARAM_TOGGLE_PLAY__ = togglePlay;
        try {{ window.parent.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}
        try {{ window.parent.__SWARAM_TOGGLE_PLAY__ = togglePlay; }} catch(e) {{}}
        try {{ window.top.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}
        try {{ window.top.__SWARAM_TOGGLE_PLAY__ = togglePlay; }} catch(e) {{}}

        // Spacebar Keyboard Shortcut
        function handleKey(e) {{
            var active = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
            if (active === "input" || active === "textarea" || (e.target && e.target.isContentEditable) || (e.target && e.target.closest && e.target.closest("input, textarea"))) {{
                return;
            }}
            if (e.code === "Space" || e.key === " " || e.keyCode === 32) {{
                e.preventDefault();
                togglePlay();
            }} else if (e.code === "ArrowLeft" || e.key === "ArrowLeft") {{
                e.preventDefault();
                audio.currentTime = Math.max(0, audio.currentTime - 5);
                updateProgress();
            }} else if (e.code === "ArrowRight" || e.key === "ArrowRight") {{
                e.preventDefault();
                audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + 5);
                updateProgress();
            }}
        }}
        window.addEventListener("keydown", handleKey);
        try {{
            if (window.parent && window.parent.document) {{
                window.parent.document.addEventListener("keydown", handleKey);
            }}
        }} catch(e) {{}}
        try {{
            if (window.top && window.top.document) {{
                window.top.document.addEventListener("keydown", handleKey);
            }}
        }} catch(e) {{}}
    }})();
    </script>
    </body>
    </html>
    """
    components.html(strip_html, height=56)


# Backward-compatible alias
render_waveform_player = render_audio_player
