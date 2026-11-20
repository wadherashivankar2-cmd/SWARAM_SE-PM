"""
SWARAM // Designer Studio Sidebar Module.
Frosted-glass studio inspector providing live theme switching, SonarGrid physics controls,
editorial typography comfort adjustments, and vault/cache telemetry.
"""

import os
from typing import Any, Dict, Tuple
import streamlit as st
from src.translator import LANGUAGE_CATALOG

THEME_MODES = {
    "🌑 DARK": {
        "code": "dark",
        "bg_color": "#090A0F",
        "dot_color": "#6366F1",
        "surface_color": "#131622",
        "border_color": "#1F2437",
    },
    "☀️ LIGHT": {
        "code": "light",
        "bg_color": "#F6F5F0",
        "dot_color": "#2563EB",
        "surface_color": "#FFFFFF",
        "border_color": "#E2E0D8",
    },
    "🌈 VIBRANT": {
        "code": "vibrant",
        "bg_color": "#0D0914",
        "dot_color": "#F43F5E",
        "surface_color": "#191226",
        "border_color": "#2D2142",
    },
}

DEFAULT_PHYSICS = {
    "speed": 260.0,
    "spacing": 26,
    "amplitude": 2.2,
    "ping_every": 2.4,
    "interactive": True,
    "font_scale": 1.02,
    "base_opacity": 0.18,
}


def _get_cache_counts(cache_dir: str = "data/cache") -> Tuple[int, int]:
    """Scan cache directory and return (audio_session_count, translation_cache_count)."""
    if not os.path.exists(cache_dir):
        return 0, 0
    audio_count = 0
    trans_count = 0
    for fname in os.listdir(cache_dir):
        if not fname.endswith(".json"):
            continue
        base = fname[:-5]
        # Translation files are named {audio_hash}_{target_lang_code}.json
        if any(base.endswith(f"_{code}") for code in LANGUAGE_CATALOG if code != "en"):
            trans_count += 1
        else:
            audio_count += 1
    return audio_count, trans_count


def _purge_translation_files(cache_dir: str = "data/cache") -> int:
    """Purge only localized translation cache files, keeping base audio analyses intact."""
    if not os.path.exists(cache_dir):
        return 0
    purged = 0
    for fname in os.listdir(cache_dir):
        if not fname.endswith(".json"):
            continue
        base = fname[:-5]
        if any(base.endswith(f"_{code}") for code in LANGUAGE_CATALOG if code != "en"):
            try:
                os.remove(os.path.join(cache_dir, fname))
                purged += 1
            except OSError:
                pass
    return purged


def render_designer_sidebar(cache_dir: str = "data/cache") -> Dict[str, Any]:
    """
    Render sleek frosted-glass Designer Studio Inspector in Streamlit sidebar.

    Returns:
        Configuration dictionary containing:
        - 'theme': Active visual mode ('dark', 'light', 'vibrant')
        - 'font_scale': Editorial reader font scale float
        - 'grid': SonarGrid physics parameters dict (speed, spacing, amplitude, etc.)
    """
    # Initialize defaults in session state
    if "ui_theme" not in st.session_state:
        st.session_state["ui_theme"] = "dark"
    if "sonar_speed" not in st.session_state:
        st.session_state["sonar_speed"] = DEFAULT_PHYSICS["speed"]
    if "sonar_spacing" not in st.session_state:
        st.session_state["sonar_spacing"] = DEFAULT_PHYSICS["spacing"]
    if "sonar_amplitude" not in st.session_state:
        st.session_state["sonar_amplitude"] = DEFAULT_PHYSICS["amplitude"]
    if "sonar_ping_every" not in st.session_state:
        st.session_state["sonar_ping_every"] = DEFAULT_PHYSICS["ping_every"]
    if "sonar_interactive" not in st.session_state:
        st.session_state["sonar_interactive"] = DEFAULT_PHYSICS["interactive"]
    if "reader_font_scale" not in st.session_state:
        st.session_state["reader_font_scale"] = DEFAULT_PHYSICS["font_scale"]

    with st.sidebar:
        # Header Badge
        st.markdown(
            """<div style="padding: 0.5rem 0 0.85rem 0; border-bottom: 1px solid rgba(139, 92, 246, 0.25); margin-bottom: 1.25rem;">
    <div style="font-family: 'SF Mono', 'Fira Code', monospace; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.14em; color: #A5B4FC;">
        ◈ SWARAM // STUDIO INSPECTOR
    </div>
    <div style="font-size: 0.72rem; color: #94A3B8; margin-top: 0.2rem; font-family: monospace;">
        RUNTIME CONTROLS & PHYSICS
    </div>
</div>""",
            unsafe_allow_html=True,
        )

        # 1. Atmosphere & Theme Switcher
        st.markdown('<div class="hero-sub" style="font-size: 0.68rem; margin-bottom: 0.35rem;">1. ATMOSPHERE & VISUAL PALETTE</div>', unsafe_allow_html=True)
        theme_keys = list(THEME_MODES.keys())
        current_theme_code = st.session_state["ui_theme"]
        current_idx = 0
        for i, k in enumerate(theme_keys):
            if THEME_MODES[k]["code"] == current_theme_code:
                current_idx = i
                break

        selected_theme_label = st.radio(
            "ATMOSPHERE // PALETTE",
            options=theme_keys,
            index=current_idx,
            horizontal=True,
            label_visibility="collapsed",
        )
        active_theme_info = THEME_MODES[selected_theme_label]
        if active_theme_info["code"] != st.session_state["ui_theme"]:
            st.session_state["ui_theme"] = active_theme_info["code"]
            st.rerun()

        st.markdown("<hr style='border-color: rgba(139, 92, 246, 0.15); margin: 1.1rem 0 0.9rem 0;'>", unsafe_allow_html=True)

        # 2. Live SonarGrid Physics (21st.dev Controls)
        st.markdown('<div class="hero-sub" style="font-size: 0.68rem; margin-bottom: 0.35rem;">2. 21ST.DEV SONAR PHYSICS</div>', unsafe_allow_html=True)

        speed_val = st.slider(
            "Wave Speed (px/s)",
            min_value=120.0,
            max_value=450.0,
            value=float(st.session_state["sonar_speed"]),
            step=10.0,
            key="sonar_speed",
        )

        spacing_val = st.slider(
            "Grid Spacing (px)",
            min_value=18,
            max_value=40,
            value=int(st.session_state["sonar_spacing"]),
            step=1,
            key="sonar_spacing",
        )

        amplitude_val = st.slider(
            "Pulse Amplitude",
            min_value=1.0,
            max_value=4.0,
            value=float(st.session_state["sonar_amplitude"]),
            step=0.1,
            key="sonar_amplitude",
        )

        ping_every_val = st.slider(
            "Auto Ping (sec)",
            min_value=0.0,
            max_value=5.0,
            value=float(st.session_state["sonar_ping_every"]),
            step=0.2,
            key="sonar_ping_every",
        )

        interactive_val = st.toggle(
            "Interactive Tap Ripples",
            value=bool(st.session_state["sonar_interactive"]),
            key="sonar_interactive",
        )

        if st.button("RESET GRID DEFAULTS", type="secondary", use_container_width=True):
            st.session_state["sonar_speed"] = DEFAULT_PHYSICS["speed"]
            st.session_state["sonar_spacing"] = DEFAULT_PHYSICS["spacing"]
            st.session_state["sonar_amplitude"] = DEFAULT_PHYSICS["amplitude"]
            st.session_state["sonar_ping_every"] = DEFAULT_PHYSICS["ping_every"]
            st.session_state["sonar_interactive"] = DEFAULT_PHYSICS["interactive"]
            st.session_state["reader_font_scale"] = DEFAULT_PHYSICS["font_scale"]
            st.rerun()

        st.markdown("<hr style='border-color: rgba(139, 92, 246, 0.15); margin: 1.1rem 0 0.9rem 0;'>", unsafe_allow_html=True)

        # 3. Editorial Reading Comfort
        st.markdown('<div class="hero-sub" style="font-size: 0.68rem; margin-bottom: 0.35rem;">3. EDITORIAL READING COMFORT</div>', unsafe_allow_html=True)
        font_scale_val = st.slider(
            "Reader Font Scale",
            min_value=0.90,
            max_value=1.20,
            value=float(st.session_state["reader_font_scale"]),
            step=0.02,
            format="%.2fx",
            key="reader_font_scale",
        )

        st.markdown("<hr style='border-color: rgba(139, 92, 246, 0.15); margin: 1.1rem 0 0.9rem 0;'>", unsafe_allow_html=True)

        # 4. Vault & Cache Telemetry
        st.markdown('<div class="hero-sub" style="font-size: 0.68rem; margin-bottom: 0.45rem;">4. VAULT & CACHE TELEMETRY</div>', unsafe_allow_html=True)
        audio_cnt, trans_cnt = _get_cache_counts(cache_dir)
        st.markdown(
            f"""<div style="display: flex; gap: 0.5rem; margin-bottom: 0.75rem;">
    <div style="flex: 1; background: rgba(99, 102, 241, 0.08); border: 1px solid rgba(99, 102, 241, 0.25); border-radius: 8px; padding: 0.45rem 0.6rem; text-align: center;">
        <div style="font-family: monospace; font-size: 0.62rem; color: #94A3B8; text-transform: uppercase;">AUDIO VAULT</div>
        <div style="font-family: monospace; font-size: 1.05rem; font-weight: 700; color: #A5B4FC;">{audio_cnt}</div>
    </div>
    <div style="flex: 1; background: rgba(16, 185, 129, 0.08); border: 1px solid rgba(16, 185, 129, 0.25); border-radius: 8px; padding: 0.45rem 0.6rem; text-align: center;">
        <div style="font-family: monospace; font-size: 0.62rem; color: #94A3B8; text-transform: uppercase;">TRANSLATIONS</div>
        <div style="font-family: monospace; font-size: 1.05rem; font-weight: 700; color: #6EE7B7;">{trans_cnt}</div>
    </div>
</div>""",
            unsafe_allow_html=True,
        )

        if st.button("PURGE TRANSLATION CACHE", type="secondary", use_container_width=True):
            purged = _purge_translation_files(cache_dir)
            st.success(f"Purged {purged} translation files. Audio vault intact.")
            st.rerun()

    return {
        "theme": active_theme_info["code"],
        "font_scale": font_scale_val,
        "grid": {
            "bg_color": active_theme_info["bg_color"],
            "dot_color": active_theme_info["dot_color"],
            "surface_color": active_theme_info.get("surface_color", "#131622"),
            "border_color": active_theme_info.get("border_color", "#1F2437"),
            "spacing": int(spacing_val),
            "speed": float(speed_val),
            "amplitude": float(amplitude_val),
            "ping_every": float(ping_every_val),
            "base_opacity": 0.18,
            "interactive": bool(interactive_val),
        },
    }

