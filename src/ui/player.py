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
        background: rgba(15, 15, 20, 0.88);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(99, 102, 241, 0.35);
        border-radius: 10px;
        padding: 0.75rem 1.15rem;
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }}

    .player-deck:hover {{
        border-color: rgba(99, 102, 241, 0.55);
        box-shadow: 0 10px 36px rgba(99, 102, 241, 0.12);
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
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.3);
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
        background: #6366F1;
        box-shadow: 0 0 8px #6366F1;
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
        border: 1px solid rgba(255, 255, 255, 0.06);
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
        border: 1px solid rgba(255, 255, 255, 0.12);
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
        background: rgba(99, 102, 241, 0.2);
        border-color: #8B5CF6;
        color: #FFFFFF;
        box-shadow: 0 0 12px rgba(99, 102, 241, 0.3);
        transform: translateY(-1px);
    }}

    .deck-btn:active {{
        transform: scale(0.96);
    }}

    .play-btn {{
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        border: 1px solid rgba(255, 255, 255, 0.28);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.3), 0 4px 16px rgba(99, 102, 241, 0.4);
        padding: 0.35rem 1rem;
        font-size: 0.78rem;
    }}

    .play-btn:hover {{
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.4), 0 6px 20px rgba(139, 92, 246, 0.6);
        filter: brightness(1.08);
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
        border: 1px solid rgba(255, 255, 255, 0.08);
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
        background: rgba(99, 102, 241, 0.3);
        color: #FFFFFF;
        font-weight: 600;
        box-shadow: 0 0 8px rgba(99, 102, 241, 0.35);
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
                    var grad = ctx.createLinearGradient(0, y, 0, y + rawH);
                    grad.addColorStop(0, "#A5B4FC");
                    grad.addColorStop(0.5, "#818CF8");
                    grad.addColorStop(1, "#6366F1");
                    ctx.fillStyle = grad;
                }} else {{
                    ctx.fillStyle = "rgba(99, 102, 241, 0.22)";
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
                        ctx.fillStyle = "rgba(165, 180, 252, 0.65)";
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
        try {{ window.parent.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}
        try {{ window.top.__SWARAM_SEEK__ = seekAndPlay; }} catch(e) {{}}

        window.addEventListener("message", function(ev) {{
            if (ev.data && ev.data.type === "SWARAM_SEEK") {{
                seekAndPlay(ev.data.seconds);
            }}
        }});

        // Keyboard Shortcuts (Space for Play/Pause, Left/Right for -5s/+5s)
        function handleKey(e) {{
            var active = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
            if (active === "input" || active === "textarea" || (e.target && e.target.isContentEditable)) {{
                return;
            }}
            if (e.code === "Space") {{
                e.preventDefault();
                togglePlay();
            }} else if (e.code === "ArrowLeft") {{
                e.preventDefault();
                audio.currentTime = Math.max(0, audio.currentTime - 5);
                updateProgress();
            }} else if (e.code === "ArrowRight") {{
                e.preventDefault();
                audio.currentTime = Math.min(audio.duration || Infinity, audio.currentTime + 5);
                updateProgress();
            }}
        }}
        window.addEventListener("keydown", handleKey);
        try {{ window.parent.document.addEventListener("keydown", handleKey); }} catch(e) {{}}
    }})();
    </script>
    </body>
    </html>
    """
    components.html(deck_html, height=155)
