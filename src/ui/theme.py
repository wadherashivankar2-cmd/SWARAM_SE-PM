"""
SWARAM // Design System & Multi-Mode Theme Engine Module.
Supports 3 distinct visual palettes ('dark' Midnight Terminal, 'light' Editorial Paper, 'vibrant' Aurora Prism)
and dynamic typography scaling for long-form reading comfort.
"""

from typing import Any, Dict, List
import streamlit as st

THEME_PALETTES: Dict[str, Dict[str, str]] = {
    "dark": {
        "color_a": "#0B0C10",
        "color_b": "#151821",
        "color_b_border": "#262B38",
        "color_c": "#FACC15",
        "color_c_glow": "rgba(250, 204, 21, 0.25)",
        "color_c_ink": "#0B0C10",
        "notes_canvas": "#10131C",
        "notes_canvas_border": "rgba(250, 204, 21, 0.32)",
        "toggle_contrast": "#22D3EE",
        "toggle_contrast_hover": "#38BDF8",
        "toggle_contrast_text": "#0B0C10",
        "toggle_contrast_glow": "rgba(34, 211, 238, 0.45)",
        "text_primary": "#F8FAFC",
        "text_muted": "#94A3B8",
        "bg": "#0B0C10",
        "body_bg": "#0B0C10",
        "surface": "#151821",
        "surface_border": "#262B38",
        "surface_border_hover": "rgba(250, 204, 21, 0.48)",
        "accent_gradient": "linear-gradient(135deg, #FACC15 0%, #F59E0B 100%)",
        "accent_glow": "rgba(250, 204, 21, 0.25)",
        "accent_glow_hover": "rgba(250, 204, 21, 0.48)",
        "card_shadow": "0 8px 24px rgba(0, 0, 0, 0.55)",
        "sidebar_bg": "#0B0C10",
        "input_bg": "#151821",
        "select_bg": "#151821",
        "badge_bg": "rgba(250, 204, 21, 0.12)",
        "badge_border": "rgba(250, 204, 21, 0.35)",
        "badge_color": "#FDE047",
        "sonar_dot": "#FACC15",
    },
    "light": {
        "color_a": "#F7F5EE",
        "color_b": "#FFFFFF",
        "color_b_border": "#E2DFD5",
        "color_c": "#D97706",
        "color_c_glow": "rgba(217, 119, 6, 0.22)",
        "color_c_ink": "#FFFFFF",
        "notes_canvas": "#EFECE2",
        "notes_canvas_border": "#D6D1C2",
        "toggle_contrast": "#1D4ED8",
        "toggle_contrast_hover": "#2563EB",
        "toggle_contrast_text": "#FFFFFF",
        "toggle_contrast_glow": "rgba(29, 78, 216, 0.35)",
        "text_primary": "#0F172A",
        "text_muted": "#475569",
        "bg": "#F7F5EE",
        "body_bg": "#F7F5EE",
        "surface": "#FFFFFF",
        "surface_border": "#E2DFD5",
        "surface_border_hover": "rgba(217, 119, 6, 0.42)",
        "accent_gradient": "linear-gradient(135deg, #D97706 0%, #B45309 100%)",
        "accent_glow": "rgba(217, 119, 6, 0.22)",
        "accent_glow_hover": "rgba(217, 119, 6, 0.45)",
        "card_shadow": "0 8px 30px rgba(15, 23, 42, 0.06)",
        "sidebar_bg": "#F7F5EE",
        "input_bg": "#FFFFFF",
        "select_bg": "#FFFFFF",
        "badge_bg": "rgba(217, 119, 6, 0.10)",
        "badge_border": "rgba(217, 119, 6, 0.30)",
        "badge_color": "#D97706",
        "sonar_dot": "#D97706",
    },
    "vibrant": {
        "color_a": "#0E0918",
        "color_b": "#19112B",
        "color_b_border": "#31224F",
        "color_c": "#FDE047",
        "color_c_glow": "rgba(253, 224, 71, 0.28)",
        "color_c_ink": "#0E0918",
        "notes_canvas": "#140D24",
        "notes_canvas_border": "rgba(253, 224, 71, 0.35)",
        "toggle_contrast": "#F43F5E",
        "toggle_contrast_hover": "#FB7185",
        "toggle_contrast_text": "#FFFFFF",
        "toggle_contrast_glow": "rgba(244, 63, 94, 0.45)",
        "text_primary": "#FFF1F2",
        "text_muted": "#CBD5E1",
        "bg": "#0E0918",
        "body_bg": "#0E0918",
        "surface": "#19112B",
        "surface_border": "#31224F",
        "surface_border_hover": "rgba(253, 224, 71, 0.48)",
        "accent_gradient": "linear-gradient(135deg, #FDE047 0%, #F59E0B 100%)",
        "accent_glow": "rgba(253, 224, 71, 0.28)",
        "accent_glow_hover": "rgba(253, 224, 71, 0.48)",
        "card_shadow": "0 10px 32px rgba(0, 0, 0, 0.55)",
        "sidebar_bg": "#0E0918",
        "input_bg": "#19112B",
        "select_bg": "#19112B",
        "badge_bg": "rgba(253, 224, 71, 0.12)",
        "badge_border": "rgba(253, 224, 71, 0.38)",
        "badge_color": "#FDE047",
        "sonar_dot": "#FDE047",
    },
}


def generate_theme_css(theme_mode: str = "dark", font_scale: float = 1.02) -> str:
    """Generate dynamic CSS incorporating active palette and reader font scaling."""
    p = THEME_PALETTES.get(theme_mode.lower(), THEME_PALETTES["dark"])
    safe_font_scale = max(0.85, min(1.35, font_scale))

    return f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {{
    --color-a: {p['color_a']};
    --color-b: {p['color_b']};
    --color-b-border: {p['color_b_border']};
    --color-c: {p['color_c']};
    --color-c-glow: {p['color_c_glow']};
    --color-c-ink: {p.get('color_c_ink', '#0B0C10')};
    --notes-canvas: {p['notes_canvas']};
    --notes-canvas-border: {p.get('notes_canvas_border', 'var(--color-b-border)')};
    --toggle-contrast: {p['toggle_contrast']};
    --toggle-contrast-hover: {p['toggle_contrast_hover']};
    --toggle-contrast-text: {p['toggle_contrast_text']};
    --toggle-contrast-glow: {p['toggle_contrast_glow']};
    --text-primary: {p['text_primary']};
    --text-muted: {p['text_muted']};

    --swaram-bg: {p['color_a']};
    --swaram-body-bg: {p['color_a']};
    --swaram-surface: {p['color_b']};
    --swaram-surface-border: {p['color_b_border']};
    --swaram-surface-border-hover: {p['surface_border_hover']};
    --swaram-text-primary: {p['text_primary']};
    --swaram-text-muted: {p['text_muted']};
    --swaram-accent-gradient: {p['accent_gradient']};
    --swaram-accent-glow: {p['color_c_glow']};
    --swaram-accent-glow-hover: {p['accent_glow_hover']};
    --swaram-card-shadow: {p['card_shadow']};
    --swaram-sidebar-bg: {p['color_a']};
    --swaram-input-bg: {p['color_b']};
    --swaram-select-bg: {p['color_b']};
    --swaram-badge-bg: {p['badge_bg']};
    --swaram-badge-border: {p['badge_border']};
    --swaram-badge-color: {p['badge_color']};
    --swaram-sonar-dot: {p['color_c']};
    --swaram-font-scale: {safe_font_scale}rem;
    --primary-color: {p['color_c']};
    --primary-color-80: {p['color_c']};
    --primary-color-20: {p['color_c_glow']};
}}

/* Canvas & Global Reset */
html, body {{
    background-color: var(--color-a) !important;
    background: var(--color-a) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow-x: hidden !important;
}}

[data-testid="stAppViewContainer"], [data-testid="stApp"], .main {{
    background-color: transparent !important;
}}

/* Dynamic Viewport Shift when Notes Studio is Active */
html:has(#swaram-notes-active),
body:has(#swaram-notes-active),
[data-testid="stAppViewContainer"]:has(#swaram-notes-active),
[data-testid="stApp"]:has(#swaram-notes-active) {{
    background-color: var(--notes-canvas) !important;
    background: var(--notes-canvas) !important;
    transition: background-color 0.25s ease !important;
}}

.main .block-container {{
    position: relative !important;
    z-index: 1 !important;
    padding: 3.6rem 2.8rem 4rem 2.8rem !important;
    padding-top: 3.6rem !important;
    max-width: 1380px !important;
    color: var(--text-primary) !important;
}}

/* Hide Streamlit Component Iframe footprint */
div[data-testid="stCustomComponentV1"],
iframe[title="streamlit.components.v1.html"] {{
    position: absolute !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    border: none !important;
    pointer-events: none !important;
}}

[data-testid="stHeader"] {{
    background-color: transparent !important;
}}

.stMarkdown, div[data-testid="stVerticalBlock"] > div {{
    color: var(--swaram-text-primary);
}}

/* Sonar Grid Editorial Hero Banner */
.sonar-hero-container {{
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 2.25rem 1rem 1.75rem 1rem;
    margin-bottom: 1.5rem;
}}

.sonar-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--swaram-badge-color) !important;
    background: var(--swaram-badge-bg) !important;
    border: 1px solid var(--swaram-badge-border) !important;
    padding: 0.35rem 0.95rem;
    border-radius: 9999px;
    margin-bottom: 1.15rem;
    box-shadow: 0 0 16px var(--swaram-badge-bg);
}}

.sonar-badge-dot {{
    color: var(--swaram-sonar-dot);
    font-size: 0.65rem;
    animation: sonar-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}}

@keyframes sonar-pulse {{
    0%, 100% {{ opacity: 1; transform: scale(1); }}
    50% {{ opacity: 0.35; transform: scale(0.85); }}
}}

.sonar-hero-headline {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: clamp(2.4rem, 4vw, 3.4rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em !important;
    line-height: 1.15;
    color: var(--swaram-text-primary) !important;
    margin: 0 0 0.85rem 0;
}}

.sonar-hero-subline {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 1.05rem;
    font-weight: 400;
    line-height: 1.6;
    color: var(--swaram-text-muted) !important;
    max-width: 640px;
    margin: 0 auto;
}}

/* Surface Containers & Frosted Glass Panels */
.terminal-card,
.chapter-card,
.telemetry-card,
.metric-tile,
.transcript-card,
.inflection-card,
.deck-card,
[data-testid="stExpander"],
[data-testid="stFileUploader"] section,
div[data-testid="stFileUploadDropzone"],
.compact-ribbon-tile,
.editorial-brief-hero,
.editorial-chapter-card {{
    background: var(--swaram-surface) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border: 1px solid var(--swaram-surface-border) !important;
    border-radius: 16px !important;
    color: var(--swaram-text-primary) !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.22) !important;
}}

.terminal-card,
.chapter-card {{
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}}

.terminal-card:hover,
.chapter-card:hover,
.telemetry-card:hover,
.metric-tile:hover,
.inflection-card:hover,
.compact-ribbon-tile:hover,
.editorial-chapter-card:hover {{
    border-color: var(--swaram-surface-border-hover) !important;
}}

.card-header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    flex-wrap: wrap;
    gap: 0.5rem;
}}

/* Monospace Badges & Stamps */
.mono-stamp {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--swaram-text-muted);
    background: var(--swaram-badge-bg);
    border: 1px solid var(--swaram-surface-border);
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    display: inline-block;
}}

.timestamp-badge {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    color: var(--swaram-badge-color);
    background: var(--swaram-badge-bg);
    border: 1px solid var(--swaram-badge-border);
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
}}

.emotion-pill {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.2rem 0.55rem;
    border-radius: 4px;
    font-weight: 500;
}}

.emotion-pill-joy {{
    color: #10B981;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.3);
}}

.emotion-pill-neutral {{
    color: #9CA3AF;
    background: rgba(156, 163, 175, 0.08);
    border: 1px solid rgba(156, 163, 175, 0.3);
}}

.emotion-pill-surprise {{
    color: #F59E0B;
    background: rgba(245, 158, 11, 0.08);
    border: 1px solid rgba(245, 158, 11, 0.3);
}}

.emotion-pill-sadness {{
    color: #3B82F6;
    background: rgba(59, 130, 246, 0.08);
    border: 1px solid rgba(59, 130, 246, 0.3);
}}

.emotion-pill-anger {{
    color: #EF4444;
    background: rgba(239, 68, 68, 0.08);
    border: 1px solid rgba(239, 68, 68, 0.3);
}}

.emotion-pill-fear {{
    color: #EC4899;
    background: rgba(236, 72, 153, 0.08);
    border: 1px solid rgba(236, 72, 153, 0.3);
}}

.emotion-pill-disgust {{
    color: #8B5CF6;
    background: rgba(139, 92, 246, 0.08);
    border: 1px solid rgba(139, 92, 246, 0.3);
}}

.chapter-title {{
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--swaram-text-primary) !important;
    margin: 0.25rem 0 0.5rem 0;
}}

.chapter-text {{
    font-size: calc(var(--swaram-font-scale) * 1.05) !important;
    line-height: 1.65;
    color: var(--swaram-text-primary) !important;
    margin-bottom: 0.65rem;
}}

/* Metric Bar Container */
.metric-tile, .telemetry-card {{
    padding: 1rem 1.25rem;
    border-radius: 8px;
}}

.metric-label {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--swaram-text-muted) !important;
    margin-bottom: 0.3rem;
}}

.metric-val {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 1.45rem !important;
    font-weight: 700 !important;
    color: var(--swaram-text-primary) !important;
}}

/* Compact Signal Ribbon (Tier 1) */
.compact-ribbon-tile {{
    padding: 0.55rem 0.85rem !important;
    display: flex;
    flex-direction: column;
    justify-content: center;
    transition: border-color 0.18s ease;
}}

.compact-ribbon-label {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: var(--swaram-text-muted) !important;
    margin-bottom: 0.2rem;
}}

.compact-ribbon-val {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 1.35rem !important;
    font-weight: 700 !important;
    color: var(--swaram-text-primary) !important;
}}

/* Highlighted Editorial Hero (Tier 2) */
.editorial-brief-hero {{
    border-left: 3px solid var(--color-c) !important;
    border-radius: 12px !important;
    padding: 1.6rem 2rem !important;
    margin-top: 1.25rem !important;
    margin-bottom: 2rem !important;
}}

.brief-bullet-item {{
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 1rem;
}}

.brief-bullet-item:last-child {{
    margin-bottom: 0;
}}

.brief-bullet-pill {{
    background: var(--color-c) !important;
    border: 1px solid var(--color-c) !important;
    color: var(--color-c-ink) !important;
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-weight: 700;
    font-size: 0.78rem;
    padding: 0.2rem 0.65rem;
    border-radius: 6px;
    flex-shrink: 0;
    margin-top: 0.25rem;
}}

.brief-bullet-text {{
    font-size: calc(var(--swaram-font-scale) * 1.08) !important;
    line-height: 1.75;
    color: var(--swaram-text-primary) !important;
}}

/* Editorial Chapter Cards */
.editorial-chapter-card {{
    border-radius: 12px !important;
    padding: 1.5rem 1.75rem !important;
    margin-bottom: 1.5rem !important;
    transition: all 0.2s ease !important;
}}

.editorial-chapter-title {{
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--swaram-text-primary) !important;
    line-height: 1.35;
    margin: 0.4rem 0 0.75rem 0;
}}

.editorial-chapter-text {{
    font-size: calc(var(--swaram-font-scale) * 1.08) !important;
    line-height: 1.75;
    color: var(--swaram-text-primary) !important;
    margin-bottom: 0.75rem;
}}

.hero-sub {{
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--swaram-text-muted) !important;
}}

/* =========================================================================
   INTERACTIVE BUTTONS: 21st.dev SonarGrid Tactical Design System
   ========================================================================= */

div[data-testid="stButton"] > button,
div[data-testid="stDownloadButton"] > button,
div.stButton > button,
div.stDownloadButton > button {{
    min-height: 56px !important;
    padding: 0.9rem 1.75rem !important;
    border-radius: 10px !important;
    width: 100% !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-sizing: border-box !important;
    cursor: pointer !important;
    outline: none !important;
}}

div[data-testid="stButton"] > button p,
div[data-testid="stDownloadButton"] > button p,
div.stButton > button p,
div.stDownloadButton > button p {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    margin: 0 !important;
}}

/* =========================================================================
   HUGE HIGH-CONTRAST OPEN / CLOSE NOTES CTA BUTTONS
   ========================================================================= */

div.st-key-toggle_notes_open > button,
div.st-key-toggle_notes_close > button,
div[data-testid="stButton"] > button[key="toggle_notes_open"],
div[data-testid="stButton"] > button[key="toggle_notes_close"] {{
    min-height: 64px !important;
    padding: 16px 28px !important;
    font-size: 1.08rem !important;
    font-weight: 800 !important;
    letter-spacing: 0.14em !important;
    border-radius: 14px !important;
    background: var(--toggle-contrast) !important;
    color: var(--toggle-contrast-text) !important;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
    box-shadow: 0 8px 26px var(--toggle-contrast-glow) !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
    width: 100% !important;
    text-transform: uppercase !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    cursor: pointer !important;
}}

div.st-key-toggle_notes_open > button p,
div.st-key-toggle_notes_close > button p {{
    color: var(--toggle-contrast-text) !important;
    font-size: 1.08rem !important;
    font-weight: 800 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    margin: 0 !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.6rem !important;
}}

div.st-key-toggle_notes_open > button:hover,
div.st-key-toggle_notes_close > button:hover {{
    transform: translateY(-2px) !important;
    background: var(--toggle-contrast-hover) !important;
    box-shadow: 0 0 32px var(--toggle-contrast-glow), 0 12px 30px rgba(0, 0, 0, 0.3) !important;
    filter: brightness(1.05) !important;
    color: var(--toggle-contrast-text) !important;
}}

div.st-key-toggle_notes_open > button:active,
div.st-key-toggle_notes_close > button:active {{
    transform: translateY(0px) scale(0.99) !important;
}}

/* Primary CTA Button */
button[kind="primary"],
div[data-testid="stButton"] > button[kind="primary"],
div[data-testid="stButton"] > button[data-testid="baseButton-primary"],
div.stButton > button[kind="primary"] {{
    background: var(--color-c) !important;
    color: var(--color-c-ink) !important;
    border: 1px solid rgba(255, 255, 255, 0.22) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 8px 28px var(--color-c-glow) !important;
}}

button[kind="primary"] p,
div[data-testid="stButton"] > button[kind="primary"] p,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"] p,
div.stButton > button[kind="primary"] p {{
    color: var(--color-c-ink) !important;
}}

button[kind="primary"]:hover,
div[data-testid="stButton"] > button[kind="primary"]:hover,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:hover,
div.stButton > button[kind="primary"]:hover {{
    transform: translateY(-2px) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 12px 36px var(--color-c-glow) !important;
    filter: brightness(1.1) !important;
    color: var(--color-c-ink) !important;
}}

button[kind="primary"]:hover p,
div[data-testid="stButton"] > button[kind="primary"]:hover p,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:hover p,
div.stButton > button[kind="primary"]:hover p {{
    color: var(--color-c-ink) !important;
}}

button[kind="primary"]:active,
div[data-testid="stButton"] > button[kind="primary"]:active,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:active,
div.stButton > button[kind="primary"]:active {{
    transform: translateY(0px) scale(0.985) !important;
}}

/* Secondary Buttons */
button[kind="secondary"],
div[data-testid="stButton"] > button[kind="secondary"],
div[data-testid="stDownloadButton"] > button,
div.stButton > button[kind="secondary"],
div.stDownloadButton > button {{
    background: var(--color-b) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--color-b-border) !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15) !important;
}}

button[kind="secondary"]:hover,
div[data-testid="stButton"] > button[kind="secondary"]:hover,
div[data-testid="stDownloadButton"] > button:hover,
div.stButton > button[kind="secondary"]:hover,
div.stDownloadButton > button:hover {{
    transform: translateY(-2px) !important;
    border-color: var(--color-c) !important;
    color: var(--text-primary) !important;
}}

button[kind="secondary"] p,
div[data-testid="stDownloadButton"] > button p {{
    color: var(--text-primary) !important;
}}

/* =========================================================================
   STREAMLIT FORM CONTROLS & SIDEBAR STYLING
   ========================================================================= */

/* Inputs & Dropdowns */
div[data-testid="stTextInput"] input {{
    background-color: var(--color-b) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid var(--color-b-border) !important;
    color: var(--text-primary) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 6px !important;
}}

div[data-testid="stTextInput"] input:focus {{
    border-color: var(--color-c) !important;
    box-shadow: 0 0 10px var(--color-c-glow) !important;
}}

div[data-baseweb="select"] > div {{
    background-color: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    color: var(--text-primary) !important;
}}

div[data-baseweb="select"] * {{
    color: var(--text-primary) !important;
}}

div[data-baseweb="popover"], div[data-baseweb="menu"], ul[role="listbox"] {{
    background-color: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
}}

li[role="option"] {{
    color: var(--text-primary) !important;
}}

li[role="option"]:hover, li[aria-selected="true"] {{
    background: var(--color-c-glow) !important;
}}

[data-testid="stRadio"] label,
[data-testid="stRadio"] div,
[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {{
    color: var(--text-primary) !important;
}}

/* =========================================================================
   STREAMLIT FORM CONTROLS & NATIVE ACCENT OVERRIDES (NO #FF4B4B LEAKS)
   ========================================================================= */

/* Sliders */
div[data-testid="stSlider"] div[role="slider"],
div[data-baseweb="slider"] div[role="slider"] {{
    background-color: var(--color-c) !important;
    border-color: var(--color-c) !important;
    box-shadow: 0 0 10px var(--color-c-glow) !important;
}}

div[data-testid="stSlider"] [data-testid="stThumbValue"] {{
    color: var(--color-c) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-weight: 700 !important;
}}

div[data-testid="stSlider"] div[data-baseweb="slider"] > div > div:first-child,
div[data-baseweb="slider"] div[style*="background-color: rgb(255, 75, 75)"],
div[data-baseweb="slider"] div[style*="background-color:#FF4B4B"],
div[data-baseweb="slider"] div[style*="background-color: #FF4B4B"],
div[data-baseweb="slider"] div[style*="background-color: #ff4b4b"] {{
    background: var(--color-c) !important;
    background-color: var(--color-c) !important;
}}

div[data-testid="stSlider"] div[data-baseweb="slider"] div[style*="rgb(255, 75, 75)"],
div[data-testid="stSlider"] div[data-baseweb="slider"] div[style*="#FF4B4B"],
div[data-testid="stSlider"] div[data-baseweb="slider"] div[style*="#ff4b4b"] {{
    background: var(--color-c) !important;
    background-color: var(--color-c) !important;
}}

/* Radios */
div[data-testid="stRadio"] div[role="radiogroup"] label div[data-testid="stMarkdownContainer"] p {{
    color: var(--text-primary) !important;
}}

div[data-testid="stRadio"] input[type="radio"]:checked + div,
div[data-baseweb="radio"] input[type="radio"]:checked + div {{
    border-color: var(--color-c) !important;
    background-color: var(--color-c) !important;
}}

div[data-testid="stRadio"] input[type="radio"]:checked + div > div,
div[data-baseweb="radio"] input[type="radio"]:checked + div > div {{
    background-color: var(--color-c-ink) !important;
}}

div[data-testid="stRadio"] div[aria-checked="true"],
div[data-baseweb="radio"] div[aria-checked="true"] {{
    border-color: var(--color-c) !important;
}}

div[data-testid="stRadio"] div[aria-checked="true"] > div,
div[data-baseweb="radio"] div[aria-checked="true"] > div {{
    background-color: var(--color-c) !important;
}}

/* Checkboxes & Toggle Switches */
div[data-testid="stCheckbox"] input:checked + div,
label[data-baseweb="checkbox"] input:checked + div {{
    background-color: var(--color-c) !important;
    border-color: var(--color-c) !important;
    box-shadow: 0 0 10px var(--color-c-glow) !important;
}}

div[data-testid="stCheckbox"] div[aria-checked="true"],
label[data-baseweb="checkbox"] div[aria-checked="true"] {{
    background-color: var(--color-c) !important;
    border-color: var(--color-c) !important;
}}

/* Catch-all for native Streamlit #FF4B4B accent leak */
div[data-testid="stSlider"] *[style*="rgb(255, 75, 75)"],
div[data-testid="stRadio"] *[style*="rgb(255, 75, 75)"],
div[data-testid="stCheckbox"] *[style*="rgb(255, 75, 75)"],
label[data-baseweb="checkbox"] *[style*="rgb(255, 75, 75)"],
div[data-baseweb="slider"] *[style*="rgb(255, 75, 75)"],
div[data-baseweb="radio"] *[style*="rgb(255, 75, 75)"],
div[data-baseweb="slider"] *[style*="#FF4B4B"],
div[data-baseweb="slider"] *[style*="#ff4b4b"],
div[data-baseweb="radio"] *[style*="#FF4B4B"],
div[data-baseweb="radio"] *[style*="#ff4b4b"],
div[data-baseweb="checkbox"] *[style*="#FF4B4B"],
div[data-baseweb="checkbox"] *[style*="#ff4b4b"] {{
    background-color: var(--color-c) !important;
    border-color: var(--color-c) !important;
}}

/* Sidebar Inspector */
section[data-testid="stSidebar"] {{
    background: var(--color-a) !important;
    border-right: 1px solid var(--color-b-border) !important;
    backdrop-filter: blur(12px) !important;
}}

section[data-testid="stSidebar"] * {{
    color: var(--text-primary);
}}

section[data-testid="stSidebar"] [data-testid="stSlider"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
    color: var(--text-primary) !important;
}}

/* =========================================================================
   MULTILINGUAL COGNITION STUDIO: High-Visibility Script Switcher Bar
   ========================================================================= */

.lang-studio-banner {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
    margin-top: 1.5rem !important;
    margin-bottom: 0.85rem !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: var(--swaram-card-shadow) !important;
}}

.lang-studio-header {{
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 0.75rem !important;
}}

.lang-studio-title {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.84rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: var(--text-primary) !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.5rem !important;
}}

.lang-active-status-pill {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.74rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    background: var(--color-c-glow) !important;
    color: var(--color-c) !important;
    border: 1px solid var(--color-c) !important;
    border-radius: 9999px !important;
    padding: 0.3rem 0.9rem !important;
    box-shadow: 0 0 16px var(--color-c-glow) !important;
    animation: lang-pulse 2.5s infinite ease-in-out !important;
}}

@keyframes lang-pulse {{
    0%, 100% {{ box-shadow: 0 0 12px var(--color-c-glow); }}
    50% {{ box-shadow: 0 0 22px var(--color-c-glow); border-color: var(--color-c); }}
}}

/* Quick-Switch Language Buttons (Row 1) */
div[class*="st-key-lang_btn_"] > button {{
    min-height: 44px !important;
    height: 44px !important;
    padding: 0.35rem 0.65rem !important;
    border-radius: 9999px !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    white-space: nowrap !important;
    overflow: hidden !important;
    text-overflow: ellipsis !important;
    backdrop-filter: blur(8px) !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    color: var(--text-muted) !important;
}}

div[class*="st-key-lang_btn_"] > button p {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    white-space: nowrap !important;
    color: inherit !important;
}}

div[class*="st-key-lang_btn_"] > button:hover {{
    border-color: var(--color-c) !important;
    color: var(--text-primary) !important;
}}

div[class*="st-key-lang_btn_"] > button[kind="primary"],
div[class*="st-key-lang_btn_"] > button[data-testid="baseButton-primary"] {{
    background: var(--color-c) !important;
    color: var(--color-c-ink) !important;
    font-weight: 700 !important;
    border: 1px solid var(--color-c) !important;
    box-shadow: 0 0 16px var(--color-c-glow) !important;
}}

div[class*="st-key-lang_btn_"] > button[kind="primary"] p,
div[class*="st-key-lang_btn_"] > button[data-testid="baseButton-primary"] p {{
    color: var(--color-c-ink) !important;
}}

/* Row 2: Full Dropdown Styling */
div.st-key-lang_select_dropdown label {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: var(--swaram-text-muted) !important;
    margin-bottom: 0.35rem !important;
}}

div.st-key-lang_select_dropdown div[data-baseweb="select"] > div {{
    background: var(--swaram-select-bg) !important;
    border: 1px solid var(--swaram-surface-border) !important;
    border-radius: 8px !important;
    color: var(--swaram-text-primary) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
}}

/* =========================================================================
   FULL-SCREEN STRUCTURED EDITORIAL NOTES & MODULES STUDIO
   ========================================================================= */

.notes-workspace-container {{
    background: var(--notes-canvas) !important;
    border: 1px solid var(--notes-canvas-border) !important;
    border-radius: 24px !important;
    padding: 1.5rem 1.75rem 2.5rem 1.75rem !important;
    margin: 1rem auto 3rem auto !important;
    max-width: 880px !important;
    box-shadow: 0 16px 48px rgba(0, 0, 0, 0.35) !important;
}}

.fullscreen-reader-container {{
    max-width: 880px !important;
    margin: 0 auto !important;
    padding: 0.5rem 0 3rem 0 !important;
    font-size: 1.15rem !important;
    line-height: 1.85 !important;
}}

.notes-close-wrapper {{
    margin-top: 12px !important;
    margin-bottom: 18px !important;
    width: 100% !important;
}}

.notes-doc-title {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-size: 2.1rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em !important;
    color: var(--text-primary) !important;
    margin: 0 0 0.5rem 0 !important;
    line-height: 1.25 !important;
}}

.notes-doc-subtitle {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    color: var(--text-muted) !important;
    text-transform: uppercase !important;
    margin-bottom: 1.25rem !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.5rem !important;
    flex-wrap: wrap !important;
}}

.chapter-note-section {{
    margin-top: 32px !important;
    margin-bottom: 24px !important;
    padding: 24px 28px !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-left: 4px solid var(--color-c) !important;
    border-radius: 14px !important;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
}}

.chapter-note-heading {{
    font-size: 1.45rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.01em !important;
    color: var(--text-primary) !important;
    margin: 0 !important;
}}

.chapter-seg-block {{
    padding: 12px 16px !important;
    margin-top: 8px !important;
    background: rgba(255, 255, 255, 0.02) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 10px !important;
    transition: border-color 0.2s ease, background 0.2s ease !important;
}}

.chapter-seg-block:hover {{
    background: rgba(255, 255, 255, 0.04) !important;
    border-color: var(--color-c) !important;
}}

.fullscreen-module-card {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 14px !important;
    padding: 24px !important;
    margin-bottom: 20px !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: var(--swaram-card-shadow) !important;
}}

.fullscreen-module-header {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.16em !important;
    text-transform: uppercase !important;
    color: var(--color-c) !important;
    margin-bottom: 1.25rem !important;
    padding-bottom: 0.65rem !important;
    border-bottom: 1px solid var(--color-b-border) !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.65rem !important;
}}

.module-icon-badge {{
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: 32px !important;
    height: 32px !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 8px !important;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28) !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
    color: var(--text-muted) !important;
    flex-shrink: 0 !important;
}}

.module-icon-badge svg {{
    stroke: var(--text-muted) !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}

.module-icon-badge:hover,
.fullscreen-module-card:hover .module-icon-badge {{
    transform: translateY(-2px) scale(1.06) !important;
    border-color: var(--toggle-contrast) !important;
    box-shadow: 0 0 16px var(--toggle-contrast-glow) !important;
}}

.module-icon-badge:hover svg,
.fullscreen-module-card:hover .module-icon-badge svg {{
    stroke: var(--toggle-contrast) !important;
}}

/* Floating Quick-Jump Icon Dock */
.swaram-floating-dock {{
    position: fixed !important;
    bottom: 24px !important;
    right: 28px !important;
    z-index: 9999 !important;
    display: flex !important;
    align-items: center !important;
    gap: 8px !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 9999px !important;
    padding: 8px 12px !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    box-shadow: 0 12px 36px rgba(0, 0, 0, 0.45) !important;
}}

.floating-icon-btn, a.floating-icon-btn {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 6px !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    color: var(--text-muted) !important;
    padding: 7px 12px !important;
    border-radius: 9999px !important;
    cursor: pointer !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    text-decoration: none !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.28) !important;
}}

.floating-icon-btn svg, a.floating-icon-btn svg {{
    stroke: var(--text-muted) !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
}}

.floating-icon-btn:hover, a.floating-icon-btn:hover {{
    transform: translateY(-3px) scale(1.06) !important;
    border-color: var(--toggle-contrast) !important;
    color: var(--text-primary) !important;
    box-shadow: 0 8px 24px var(--toggle-contrast-glow) !important;
}}

.floating-icon-btn:hover svg, a.floating-icon-btn:hover svg {{
    stroke: var(--toggle-contrast) !important;
}}

.fullscreen-h1 {{
    font-size: 1.5rem !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em !important;
    color: var(--text-primary) !important;
    line-height: 1.35 !important;
    margin: 0 0 1rem 0 !important;
}}

.fullscreen-summary-para {{
    font-size: 1.15rem !important;
    line-height: 1.85 !important;
    color: var(--text-primary) !important;
    margin-bottom: 1.5rem !important;
}}

.action-bar-card {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 12px !important;
    padding: 1.25rem 1.5rem !important;
    margin: 1.5rem 0 1rem 0 !important;
    box-shadow: var(--swaram-card-shadow) !important;
}}

.fullscreen-bullet-card {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 10px !important;
    padding: 1.1rem 1.35rem !important;
    margin-bottom: 0.85rem !important;
    display: flex !important;
    align-items: flex-start !important;
    gap: 1rem !important;
}}

.fullscreen-bullet-text {{
    font-size: calc(var(--swaram-font-scale) * 1.14) !important;
    line-height: 1.8 !important;
    color: var(--text-primary) !important;
}}

.fullscreen-callout {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-left: 4px solid var(--color-c) !important;
    border-radius: 8px !important;
    padding: 1.25rem 1.6rem !important;
    margin: 1.25rem 0 !important;
    font-style: italic !important;
    font-size: calc(var(--swaram-font-scale) * 1.15) !important;
    line-height: 1.8 !important;
    color: var(--text-primary) !important;
}}

/* Structured Chapter & Pacing Table */
table.pacing-matrix-table {{
    width: 100% !important;
    border-collapse: collapse !important;
    font-size: 0.96rem !important;
    margin: 1rem 0 1.5rem 0 !important;
    background: var(--color-b) !important;
    border-radius: 8px !important;
    overflow: hidden !important;
    border: 1px solid var(--color-b-border) !important;
}}

table.pacing-matrix-table th {{
    background: var(--color-b) !important;
    color: var(--text-primary) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.76rem !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    padding: 0.95rem 1rem !important;
    border-bottom: 1px solid var(--color-b-border) !important;
    text-align: left !important;
}}

table.pacing-matrix-table td {{
    padding: 0.95rem 1rem !important;
    border-bottom: 1px solid var(--color-b-border) !important;
    color: var(--text-primary) !important;
    vertical-align: top !important;
    line-height: 1.6 !important;
}}

table.pacing-matrix-table tr:hover {{
    background: rgba(255, 255, 255, 0.03) !important;
}}

/* Full-Screen Transcript Blocks */
.fullscreen-trans-block {{
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 10px !important;
    padding: 1.1rem 1.35rem !important;
    margin-bottom: 0.85rem !important;
    transition: border-color 0.15s ease !important;
}}

.fullscreen-trans-block:hover {{
    border-color: var(--color-c) !important;
}}

.fullscreen-trans-text {{
    font-size: calc(var(--swaram-font-scale) * 1.15) !important;
    line-height: 1.85 !important;
    color: var(--text-primary) !important;
    margin-top: 0.45rem !important;
}}

/* =========================================================================
   INTERACTIVE SPEAKER ATTRIBUTION (HOVER TOOLTIP & PINNED BAR)
   ========================================================================= */

.speaker-utterance {{
    position: relative !important;
    overflow: visible !important;
    margin-top: 18px !important;
    border-left: 3px solid transparent !important;
    transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
    cursor: pointer !important;
}}

div[data-testid="stMarkdownContainer"]:has(.speaker-utterance),
div.stMarkdown:has(.speaker-utterance) {{
    overflow: visible !important;
}}

.speaker-utterance:hover {{
    border-left-color: var(--color-c) !important;
}}

.speaker-hover-tooltip {{
    position: absolute !important;
    top: -13px !important;
    left: 14px !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-c) !important;
    color: var(--text-primary) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.68rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.08em !important;
    padding: 0.18rem 0.55rem !important;
    border-radius: 9999px !important;
    box-shadow: 0 4px 14px var(--color-c-glow) !important;
    opacity: 0 !important;
    visibility: hidden !important;
    pointer-events: none !important;
    transition: opacity 0.16s ease, transform 0.16s ease !important;
    transform: translateY(3px) !important;
    z-index: 25 !important;
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.35rem !important;
    white-space: nowrap !important;
}}

.speaker-utterance:hover .speaker-hover-tooltip {{
    opacity: 1 !important;
    visibility: visible !important;
    transform: translateY(0) !important;
}}

.speaker-utterance.speaker-linked-highlight {{
    border-left: 3px solid var(--color-c) !important;
    background: var(--color-b) !important;
    box-shadow: inset 2px 0 0 var(--color-c), 0 0 16px var(--color-c-glow) !important;
}}

.speaker-pinned-bar {{
    display: none;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.65rem;
    margin-top: 0.75rem;
    padding: 0.6rem 0.95rem;
    background: var(--color-b) !important;
    border: 1px solid var(--color-c) !important;
    border-radius: 8px !important;
    box-shadow: 0 4px 14px var(--color-c-glow) !important;
}}

/* Local Neural Pipeline Proof Strip */
.local-pipeline-strip {{
    display: flex !important;
    align-items: center !important;
    justify-content: space-between !important;
    flex-wrap: nowrap !important;
    white-space: nowrap !important;
    overflow-x: auto !important;
    gap: 0.75rem !important;
    background: var(--color-b) !important;
    border: 1px solid var(--color-b-border) !important;
    border-radius: 9999px !important;
    padding: 0.45rem 1.15rem !important;
    margin: -0.75rem auto 1.5rem auto !important;
    max-width: 1040px !important;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2) !important;
}}

.pipeline-stages {{
    display: inline-flex !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 0.45rem !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.68rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    color: var(--text-muted) !important;
}}

.stage-pill {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.35rem !important;
    color: var(--text-primary) !important;
}}

.stage-num {{
    color: var(--color-c) !important;
    font-weight: 700 !important;
}}

.stage-arrow {{
    color: var(--text-muted) !important;
    opacity: 0.6 !important;
    font-size: 0.72rem !important;
}}

.pipeline-proof-badge {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.45rem !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: var(--color-c) !important;
    background: var(--color-c-glow) !important;
    border: 1px solid var(--color-c) !important;
    padding: 0.2rem 0.65rem !important;
    border-radius: 9999px !important;
    box-shadow: 0 0 12px var(--color-c-glow) !important;
}}

.proof-dot {{
    font-size: 0.6rem !important;
    animation: sonar-pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite !important;
}}

@media (max-width: 768px) {{
    .sonar-hero-headline {{
        font-size: 2.25rem;
    }}
    .sonar-hero-subline {{
        font-size: 0.95rem;
    }}
    .local-pipeline-strip {{
        border-radius: 12px !important;
        justify-content: center !important;
    }}
}}
</style>
"""


# Default CSS string for backward compatibility
THEME_CSS = generate_theme_css("dark", 1.02)


def inject_theme(theme_mode: str = "dark", font_scale: float = 1.02) -> None:
    """Inject dynamic Midnight Terminal / Editorial Paper / Aurora Prism CSS into Streamlit DOM."""
    st.markdown(generate_theme_css(theme_mode=theme_mode, font_scale=font_scale), unsafe_allow_html=True)


def render_editorial_hero() -> None:
    """Render the centered SonarGrid Editorial Hero Header."""
    st.markdown(
        """<div class="sonar-hero-container">
    <div class="sonar-badge"><span class="sonar-badge-dot">●</span> SWARAM // LOCAL-FIRST AUDIO COGNITION</div>
    <h1 class="sonar-hero-headline">Signals, not noise.</h1>
    <p class="sonar-hero-subline">Every segment is a semantic signal from your audio stream. Upload a podcast or tap anywhere to send a sonar ping.</p>
</div>""",
        unsafe_allow_html=True,
    )


def render_neural_pipeline_strip() -> None:
    """Render sleek, subtle horizontal telemetry badge bar showing 4-stage local neural pipeline."""
    st.markdown(
        """<div class="local-pipeline-strip">
    <div class="pipeline-stages">
        <span class="stage-pill"><span class="stage-num">STAGE 01:</span> WHISPER ASR</span>
        <span class="stage-arrow">→</span>
        <span class="stage-pill"><span class="stage-num">STAGE 02:</span> DISTILROBERTA AFFECT</span>
        <span class="stage-arrow">→</span>
        <span class="stage-pill"><span class="stage-num">STAGE 03:</span> MINILM-L6 CHUNKER</span>
        <span class="stage-arrow">→</span>
        <span class="stage-pill"><span class="stage-num">STAGE 04:</span> FLAN-T5 SYNTHESIS</span>
    </div>
    <div class="pipeline-proof-badge">
        <span class="proof-dot">●</span> 100% LOCAL ON-DEVICE INFERENCE
    </div>
</div>""",
        unsafe_allow_html=True,
    )


def format_timestamp(seconds: float) -> str:
    """Format seconds into MM:SS.SS stamp."""
    mins = int(seconds // 60)
    secs = seconds % 60
    return f"{mins:02d}:{secs:05.2f}"


def get_emotion_pill_html(emotion: str, confidence: float) -> str:
    """Generate HTML for an emotion badge with signal coloring."""
    safe_emotion = emotion.lower()
    conf_pct = f"{confidence * 100:.1f}%"
    known_emotions = ["joy", "neutral", "surprise", "sadness", "anger", "fear", "disgust"]
    if safe_emotion not in known_emotions:
        safe_emotion = "neutral"
    pill_class = f"emotion-pill emotion-pill-{safe_emotion}"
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
        f"Precision:     {meta.get('model_size', 'base').upper()}",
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


def generate_formatted_markdown_notes(payload: Dict[str, Any]) -> str:
    """Generate structured Markdown (.md) cognition notes for export."""
    meta = payload.get("metadata", {})
    tone = payload.get("tone_summary", {})
    pacing = payload.get("pacing", {})
    brief = payload.get("executive_brief", {})
    chapters = payload.get("chapters", [])
    transcript = payload.get("transcript", [])

    lines = [
        f"# SWARAM // COGNITION REPORT: {meta.get('file_name', 'AUDIO STREAM')}",
        f"\n**Generated**: {meta.get('created_at', 'N/A')} | **Language**: {meta.get('language_label', 'English')}",
        f"**Duration**: {meta.get('duration_seconds', 0)}s | **Dominant Tone**: {tone.get('dominant_emotion', 'N/A').upper()} ({tone.get('average_confidence', 0)*100:.1f}%) | **Cadence**: {pacing.get('overall_wpm', 0)} WPM ({pacing.get('pacing_label', 'OPTIMAL')})",
        "\n---\n",
        "## 1. Executive Summary & Takeaways\n",
        brief.get("summary_paragraph", "Audio cognition synthesis."),
        "\n### Key Takeaways\n",
    ]

    for i, b in enumerate(brief.get("summary_bullets", []), 1):
        lines.append(f"- **[{i:02d}]**: {b}")

    pull_quotes = brief.get("pull_quotes", [])
    if pull_quotes:
        lines.append("\n### Strategic Pull Quotes\n")
        for q in pull_quotes:
            lines.append(f"> \"{q.get('quote', '')}\" — *[{format_timestamp(q.get('start', 0))}]* ({q.get('emotion', '').upper()})")

    lines.append("\n---\n\n## 2. Structured Chapter & Pacing Outline\n")
    lines.append("| Chapter | Time Window | Title | Summary | Emotion |")
    lines.append("|---|---|---|---|---|")
    for ch in chapters:
        s_ts = format_timestamp(ch.get("start", 0))
        e_ts = format_timestamp(ch.get("end", 0))
        lines.append(f"| Ch {ch.get('id', '')} | `{s_ts} -> {e_ts}` | **{ch.get('title', '')}** | {ch.get('text', '')} | `{ch.get('emotion', 'N/A').upper()}` |")

    lines.append("\n---\n\n## 3. Annotated Transcript\n")
    for s in transcript:
        s_ts = format_timestamp(s.get("start", 0))
        em = s.get("emotion", "NEUTRAL").upper()
        lines.append(f"**`[{s_ts}]`** *({em})* {s.get('text', '')}\n")

    return "\n".join(lines)


def generate_executive_html_report(payload: Dict[str, Any]) -> str:
    """
    Generate a complete, self-contained, print-ready HTML Executive Research Dossier.
    Includes Executive Synthesis, Key Takeaways, Chapter & Pacing Matrix,
    Speaker-Attributed Transcript, and a built-in window.print() header button.
    """
    meta = payload.get("metadata", {})
    tone = payload.get("tone_summary", {})
    pacing = payload.get("pacing", {})
    brief = payload.get("executive_brief", {})
    chapters = payload.get("chapters", [])
    raw_transcript = payload.get("transcript", [])

    from src.ui.visuals import assign_speaker_turns
    annotated_transcript = assign_speaker_turns(raw_transcript)

    file_name = meta.get("file_name", "Audio Stream")
    duration = f"{meta.get('duration_seconds', 0)}s"
    created_at = meta.get("created_at", "N/A")
    lang_label = meta.get("language_label", "English")
    model_size = str(meta.get("model_size", "base")).upper()
    dom_tone = str(tone.get("dominant_emotion", "NEUTRAL")).upper()
    tone_conf = f"{tone.get('average_confidence', 0.0) * 100:.1f}%"
    cadence = f"{pacing.get('overall_wpm', 0.0)} WPM"
    pacing_lbl = pacing.get("pacing_label", "OPTIMAL")
    density = f"{pacing.get('speech_density_pct', 0.0)}%"

    brief_title = brief.get("title", f"Executive Synthesis // {file_name}")
    summary_para = brief.get("summary_paragraph", "")
    if not summary_para and chapters:
        summary_para = " ".join([c.get("text", "") for c in chapters[:3]])

    # Bullets
    bullets_html = []
    for i, b in enumerate(brief.get("summary_bullets", []), 1):
        bullets_html.append(
            f'<div class="bullet-row"><span class="bullet-idx">{i:02d}</span><span class="bullet-txt">{b}</span></div>'
        )

    # Pull Quotes
    quotes_html = []
    for q in brief.get("pull_quotes", []):
        q_start = format_timestamp(float(q.get("start", 0.0)))
        q_em = str(q.get("emotion", "NEUTRAL")).upper()
        quotes_html.append(
            f'<blockquote class="dossier-quote">“{q.get("quote", "")}”<div class="quote-cite">— [{q_start}] • TONE: {q_em}</div></blockquote>'
        )

    # Chapter table rows
    ch_rows_html = []
    for ch in chapters:
        c_id = ch.get("id", "")
        s_ts = format_timestamp(float(ch.get("start", 0.0)))
        e_ts = format_timestamp(float(ch.get("end", 0.0)))
        c_title = ch.get("title", "Untitled Chapter")
        c_summary = ch.get("text", "")
        ch_dur = max(0.1, float(ch.get("end", 0.0)) - float(ch.get("start", 0.0)))
        words = len(c_summary.split())
        wpm = int(round((words / ch_dur) * 60))
        em = str(ch.get("emotion", "NEUTRAL")).upper()
        ch_rows_html.append(
            f'<tr><td class="ch-id">{c_id}</td><td class="ch-ts">{s_ts} → {e_ts}</td><td class="ch-title">{c_title}</td><td class="ch-summary">{c_summary}</td><td class="ch-wpm">{wpm} WPM</td><td class="ch-em">{em}</td></tr>'
        )

    # Transcript rows
    trans_rows_html = []
    for s in annotated_transcript:
        s_ts = format_timestamp(float(s.get("start", 0.0)))
        spk = s.get("speaker", "SPEAKER 01")
        em = str(s.get("emotion", "NEUTRAL")).upper()
        conf = f"{float(s.get('confidence', 0.5)) * 100:.1f}%"
        txt = s.get("text", "")
        trans_rows_html.append(
            f'<div class="utterance-row"><div class="utterance-meta"><span class="spk-pill">{spk}</span><span class="ts-pill">[{s_ts}]</span><span class="em-pill">{em} ({conf})</span></div><div class="utterance-text">{txt}</div></div>'
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SWARAM Dossier // {file_name}</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700;800&display=swap');
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    background: #0B0C10;
    color: #F8FAFC;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    padding: 2.5rem 1.5rem;
    line-height: 1.6;
}}
.dossier-wrapper {{
    max-width: 1040px;
    margin: 0 auto;
}}
.header-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #262B38;
    padding-bottom: 1.5rem;
    margin-bottom: 2rem;
    flex-wrap: wrap;
    gap: 1rem;
}}
.brand-title {{
    font-family: 'Fira Code', monospace;
    font-size: 0.8rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #FACC15;
}}
.dossier-main-title {{
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    margin: 0.35rem 0;
}}
.telemetry-strip {{
    display: flex;
    gap: 1.25rem;
    flex-wrap: wrap;
    font-family: 'Fira Code', monospace;
    font-size: 0.75rem;
    color: #94A3B8;
}}
.telemetry-item strong {{ color: #F8FAFC; }}
.btn-print {{
    background: #FACC15;
    color: #0B0C10;
    font-family: 'Fira Code', monospace;
    font-weight: 700;
    font-size: 0.8rem;
    letter-spacing: 0.08em;
    padding: 0.65rem 1.25rem;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(250, 204, 21, 0.3);
    transition: all 0.2s ease;
}}
.btn-print:hover {{
    background: #FDE047;
    transform: translateY(-2px);
}}
.dossier-section {{
    background: #151821;
    border: 1px solid #262B38;
    border-radius: 12px;
    padding: 1.75rem 2rem;
    margin-bottom: 2rem;
}}
.section-heading {{
    font-family: 'Fira Code', monospace;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #FACC15;
    margin-bottom: 1.2rem;
    border-bottom: 1px solid #262B38;
    padding-bottom: 0.5rem;
}}
.summary-p {{
    font-size: 1.12rem;
    line-height: 1.8;
    color: #F8FAFC;
    margin-bottom: 1.5rem;
}}
.bullet-row {{
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
    margin-bottom: 0.85rem;
}}
.bullet-idx {{
    background: #FACC15;
    color: #0B0C10;
    font-family: 'Fira Code', monospace;
    font-weight: 700;
    font-size: 0.75rem;
    padding: 0.18rem 0.55rem;
    border-radius: 4px;
    flex-shrink: 0;
    margin-top: 0.2rem;
}}
.bullet-txt {{
    font-size: 1rem;
    line-height: 1.65;
    color: #F1F5F9;
}}
.dossier-quote {{
    border-left: 3px solid #FACC15;
    padding: 0.75rem 1.25rem;
    margin: 1rem 0;
    background: rgba(250, 204, 21, 0.05);
    border-radius: 0 8px 8px 0;
    font-style: italic;
    color: #F8FAFC;
}}
.quote-cite {{
    font-family: 'Fira Code', monospace;
    font-size: 0.75rem;
    font-style: normal;
    color: #94A3B8;
    margin-top: 0.4rem;
}}
table.dossier-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.92rem;
    margin-top: 0.5rem;
}}
table.dossier-table th {{
    font-family: 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #94A3B8;
    text-align: left;
    padding: 0.75rem 0.85rem;
    border-bottom: 1px solid #262B38;
}}
table.dossier-table td {{
    padding: 0.85rem;
    border-bottom: 1px solid #1F2437;
    color: #F1F5F9;
    vertical-align: top;
}}
.ch-id {{ font-family: 'Fira Code', monospace; font-weight: 700; color: #FACC15; }}
.ch-ts {{ font-family: 'Fira Code', monospace; font-size: 0.8rem; color: #94A3B8; white-space: nowrap; }}
.ch-title {{ font-weight: 600; color: #FFFFFF; }}
.ch-summary {{ color: #CBD5E1; }}
.ch-wpm {{ font-family: 'Fira Code', monospace; font-size: 0.82rem; }}
.ch-em {{ font-family: 'Fira Code', monospace; font-size: 0.78rem; color: #A5B4FC; }}
.utterance-row {{
    padding: 0.85rem 1rem;
    border-bottom: 1px solid #1F2437;
}}
.utterance-row:last-child {{ border-bottom: none; }}
.utterance-meta {{
    display: flex;
    align-items: center;
    gap: 0.65rem;
    margin-bottom: 0.35rem;
    font-family: 'Fira Code', monospace;
    font-size: 0.74rem;
}}
.spk-pill {{
    background: rgba(250, 204, 21, 0.15);
    border: 1px solid #FACC15;
    color: #FACC15;
    font-weight: 700;
    padding: 0.15rem 0.5rem;
    border-radius: 4px;
}}
.ts-pill {{ color: #94A3B8; }}
.em-pill {{ color: #C7D2FE; }}
.utterance-text {{
    font-size: 0.98rem;
    line-height: 1.65;
    color: #E2E8F0;
}}
@media print {{
    body {{ background: #FFFFFF !important; color: #0F172A !important; padding: 0 !important; }}
    .btn-print {{ display: none !important; }}
    .header-bar {{ border-bottom: 2px solid #0F172A !important; }}
    .dossier-main-title {{ color: #0F172A !important; }}
    .brand-title {{ color: #B45309 !important; }}
    .dossier-section {{ background: #FFFFFF !important; border: 1px solid #E2E8F0 !important; box-shadow: none !important; page-break-inside: avoid; }}
    .section-heading {{ color: #B45309 !important; border-bottom: 1px solid #E2E8F0 !important; }}
    .summary-p {{ color: #0F172A !important; }}
    .bullet-txt {{ color: #1E293B !important; }}
    .bullet-idx {{ background: #FACC15 !important; color: #0B0C10 !important; }}
    table.dossier-table td {{ color: #1E293B !important; border-bottom: 1px solid #E2E8F0 !important; }}
    table.dossier-table th {{ color: #475569 !important; border-bottom: 1px solid #0F172A !important; }}
    .ch-title {{ color: #0F172A !important; }}
    .ch-id {{ color: #B45309 !important; }}
    .utterance-row {{ border-bottom: 1px solid #E2E8F0 !important; page-break-inside: avoid; }}
    .utterance-text {{ color: #1E293B !important; }}
    .spk-pill {{ background: #F1F5F9 !important; border: 1px solid #475569 !important; color: #0F172A !important; }}
    @page {{ margin: 1.5cm; }}
}}
</style>
</head>
<body>
<div class="dossier-wrapper">
    <header class="header-bar">
        <div>
            <div class="brand-title">SWARAM // LOCAL AUDIO COGNITION DOSSIER</div>
            <h1 class="dossier-main-title">{file_name}</h1>
            <div class="telemetry-strip">
                <span class="telemetry-item">DURATION: <strong>{duration}</strong></span>
                <span>•</span>
                <span class="telemetry-item">TONE: <strong>{dom_tone}</strong> ({tone_conf})</span>
                <span>•</span>
                <span class="telemetry-item">CADENCE: <strong>{cadence}</strong> ({pacing_lbl})</span>
                <span>•</span>
                <span class="telemetry-item">DENSITY: <strong>{density}</strong></span>
                <span>•</span>
                <span class="telemetry-item">ENGINE: <strong>{model_size}</strong></span>
                <span>•</span>
                <span class="telemetry-item">LOCALE: <strong>{lang_label}</strong></span>
            </div>
        </div>
        <div>
            <button onclick="window.print()" class="btn-print">🖨️ PRINT / SAVE AS PDF</button>
        </div>
    </header>

    <section class="dossier-section">
        <div class="section-heading">01 // EXECUTIVE SYNTHESIS & STRATEGIC TAKEAWAYS</div>
        <h2 style="font-size: 1.4rem; font-weight: 700; margin-bottom: 0.85rem; color: #FFFFFF;">{brief_title}</h2>
        <p class="summary-p">{summary_para}</p>
        <div style="margin-top: 1.25rem;">
            {''.join(bullets_html)}
        </div>
        {f'<div style="margin-top: 1.5rem;">{"".join(quotes_html)}</div>' if quotes_html else ''}
    </section>

    <section class="dossier-section">
        <div class="section-heading">02 // STRUCTURED CHAPTER & PACING MATRIX</div>
        <table class="dossier-table">
            <thead>
                <tr>
                    <th>#</th>
                    <th>Time Window</th>
                    <th>Chapter Heading</th>
                    <th>Summary</th>
                    <th>Cadence</th>
                    <th>Tone</th>
                </tr>
            </thead>
            <tbody>
                {''.join(ch_rows_html) if ch_rows_html else '<tr><td colspan="6" style="text-align: center; color: #94A3B8;">No chapters segmented.</td></tr>'}
            </tbody>
        </table>
    </section>

    <section class="dossier-section">
        <div class="section-heading">03 // SPEAKER-ATTRIBUTED TRANSCRIPT</div>
        <div class="transcript-list">
            {''.join(trans_rows_html) if trans_rows_html else '<p style="color: #94A3B8;">No transcript segments available.</p>'}
        </div>
    </section>
</div>
</body>
</html>"""
