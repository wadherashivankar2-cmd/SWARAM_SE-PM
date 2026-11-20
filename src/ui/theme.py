"""
SWARAM // Design System & Multi-Mode Theme Engine Module.
Supports 3 distinct visual palettes ('dark' Midnight Terminal, 'light' Editorial Paper, 'vibrant' Aurora Prism)
and dynamic typography scaling for long-form reading comfort.
"""

from typing import Any, Dict, List
import streamlit as st

THEME_PALETTES: Dict[str, Dict[str, str]] = {
    "dark": {
        "bg": "#090909",
        "body_bg": "#090909",
        "surface": "rgba(11, 11, 16, 0.80)",
        "surface_border": "rgba(99, 102, 241, 0.24)",
        "surface_border_hover": "rgba(99, 102, 241, 0.48)",
        "text_primary": "#F7F9FA",
        "text_muted": "#94A3B8",
        "accent_gradient": "linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%)",
        "accent_glow": "rgba(99, 102, 241, 0.38)",
        "accent_glow_hover": "rgba(139, 92, 246, 0.55)",
        "card_shadow": "0 8px 24px rgba(0, 0, 0, 0.45)",
        "sidebar_bg": "rgba(9, 9, 12, 0.94)",
        "input_bg": "rgba(9, 9, 9, 0.78)",
        "select_bg": "rgba(13, 13, 18, 0.88)",
        "badge_bg": "rgba(99, 102, 241, 0.08)",
        "badge_border": "rgba(99, 102, 241, 0.28)",
        "badge_color": "#A5B4FC",
        "sonar_dot": "#6366F1",
    },
    "light": {
        "bg": "#F4F6FB",
        "body_bg": "#F4F6FB",
        "surface": "rgba(255, 255, 255, 0.86)",
        "surface_border": "rgba(79, 70, 229, 0.18)",
        "surface_border_hover": "rgba(79, 70, 229, 0.42)",
        "text_primary": "#0F172A",
        "text_muted": "#475569",
        "accent_gradient": "linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%)",
        "accent_glow": "rgba(79, 70, 229, 0.28)",
        "accent_glow_hover": "rgba(124, 58, 237, 0.45)",
        "card_shadow": "0 8px 30px rgba(15, 23, 42, 0.06)",
        "sidebar_bg": "rgba(248, 250, 252, 0.94)",
        "input_bg": "rgba(255, 255, 255, 0.92)",
        "select_bg": "rgba(255, 255, 255, 0.95)",
        "badge_bg": "rgba(79, 70, 229, 0.08)",
        "badge_border": "rgba(79, 70, 229, 0.28)",
        "badge_color": "#4F46E5",
        "sonar_dot": "#4F46E5",
    },
    "vibrant": {
        "bg": "#060312",
        "body_bg": "radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.14) 0%, transparent 40%), radial-gradient(circle at 20% 80%, rgba(6, 182, 212, 0.12) 0%, transparent 45%), #060312",
        "surface": "rgba(18, 10, 36, 0.78)",
        "surface_border": "rgba(236, 72, 153, 0.35)",
        "surface_border_hover": "rgba(6, 182, 212, 0.60)",
        "text_primary": "#FFFFFF",
        "text_muted": "#CBD5E1",
        "accent_gradient": "linear-gradient(135deg, #EC4899 0%, #8B5CF6 50%, #06B6D4 100%)",
        "accent_glow": "rgba(236, 72, 153, 0.45)",
        "accent_glow_hover": "rgba(6, 182, 212, 0.60)",
        "card_shadow": "0 10px 32px rgba(236, 72, 153, 0.14)",
        "sidebar_bg": "rgba(14, 8, 28, 0.94)",
        "input_bg": "rgba(20, 10, 40, 0.82)",
        "select_bg": "rgba(24, 12, 48, 0.90)",
        "badge_bg": "rgba(236, 72, 153, 0.12)",
        "badge_border": "rgba(236, 72, 153, 0.40)",
        "badge_color": "#F472B6",
        "sonar_dot": "#EC4899",
    },
}


def generate_theme_css(theme_mode: str = "dark", font_scale: float = 1.02) -> str:
    """Generate dynamic CSS incorporating active palette and reader font scaling."""
    p = THEME_PALETTES.get(theme_mode.lower(), THEME_PALETTES["dark"])
    safe_font_scale = max(0.85, min(1.35, font_scale))

    return f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700;800&display=swap');

:root {{
    --swaram-bg: {p['bg']};
    --swaram-body-bg: {p['body_bg']};
    --swaram-surface: {p['surface']};
    --swaram-surface-border: {p['surface_border']};
    --swaram-surface-border-hover: {p['surface_border_hover']};
    --swaram-text-primary: {p['text_primary']};
    --swaram-text-muted: {p['text_muted']};
    --swaram-accent-gradient: {p['accent_gradient']};
    --swaram-accent-glow: {p['accent_glow']};
    --swaram-accent-glow-hover: {p['accent_glow_hover']};
    --swaram-card-shadow: {p['card_shadow']};
    --swaram-sidebar-bg: {p['sidebar_bg']};
    --swaram-input-bg: {p['input_bg']};
    --swaram-select-bg: {p['select_bg']};
    --swaram-badge-bg: {p['badge_bg']};
    --swaram-badge-border: {p['badge_border']};
    --swaram-badge-color: {p['badge_color']};
    --swaram-sonar-dot: {p['sonar_dot']};
    --swaram-font-scale: {safe_font_scale}rem;
}}

/* Canvas & Global Reset */
html, body {{
    background-color: var(--swaram-bg) !important;
    background: var(--swaram-body-bg) !important;
    color: var(--swaram-text-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    margin: 0 !important;
    padding: 0 !important;
    overflow-x: hidden !important;
}}

[data-testid="stAppViewContainer"], [data-testid="stApp"], .main {{
    background-color: transparent !important;
}}

.main .block-container {{
    position: relative !important;
    z-index: 1 !important;
    padding-top: 1.5rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1200px !important;
    color: var(--swaram-text-primary) !important;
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
    font-size: 3.25rem;
    font-weight: 700;
    letter-spacing: -0.03em;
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
    border-radius: 10px;
    color: var(--swaram-text-primary) !important;
    box-shadow: var(--swaram-card-shadow) !important;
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
    font-size: 1.15rem;
    font-weight: 600;
    color: var(--swaram-text-primary) !important;
    margin: 0.25rem 0 0.5rem 0;
}}

.chapter-text {{
    font-size: calc(var(--swaram-font-scale) * 0.92) !important;
    line-height: 1.55;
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
    font-size: 1.3rem;
    font-weight: 600;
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
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--swaram-text-primary) !important;
}}

/* Highlighted Editorial Hero (Tier 2) */
.editorial-brief-hero {{
    border-left: 3px solid var(--swaram-sonar-dot) !important;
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
    background: var(--swaram-badge-bg);
    border: 1px solid var(--swaram-surface-border);
    color: var(--swaram-badge-color);
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-weight: 700;
    font-size: 0.78rem;
    padding: 0.2rem 0.65rem;
    border-radius: 6px;
    flex-shrink: 0;
    margin-top: 0.25rem;
}}

.brief-bullet-text {{
    font-size: calc(var(--swaram-font-scale) * 1.0) !important;
    line-height: 1.7;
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
    font-size: calc(var(--swaram-font-scale) * 1.0) !important;
    line-height: 1.7;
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

/* Primary CTA Button */
button[kind="primary"],
div[data-testid="stButton"] > button[kind="primary"],
div[data-testid="stButton"] > button[data-testid="baseButton-primary"],
div.stButton > button[kind="primary"] {{
    background: var(--swaram-accent-gradient) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.22) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 8px 28px var(--swaram-accent-glow) !important;
}}

button[kind="primary"]:hover,
div[data-testid="stButton"] > button[kind="primary"]:hover,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:hover,
div.stButton > button[kind="primary"]:hover {{
    transform: translateY(-2px) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 12px 36px var(--swaram-accent-glow-hover) !important;
    filter: brightness(1.08) !important;
    color: #FFFFFF !important;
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
    background: var(--swaram-surface) !important;
    color: var(--swaram-text-primary) !important;
    border: 1px solid var(--swaram-surface-border) !important;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.15) !important;
}}

button[kind="secondary"]:hover,
div[data-testid="stButton"] > button[kind="secondary"]:hover,
div[data-testid="stDownloadButton"] > button:hover,
div.stButton > button[kind="secondary"]:hover,
div.stDownloadButton > button:hover {{
    transform: translateY(-2px) !important;
    border-color: var(--swaram-surface-border-hover) !important;
    color: var(--swaram-text-primary) !important;
}}

button[kind="secondary"] p,
div[data-testid="stDownloadButton"] > button p {{
    color: var(--swaram-text-primary) !important;
}}

/* =========================================================================
   STREAMLIT FORM CONTROLS & SIDEBAR STYLING
   ========================================================================= */

/* Inputs & Dropdowns */
div[data-testid="stTextInput"] input {{
    background-color: var(--swaram-input-bg) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid var(--swaram-surface-border) !important;
    color: var(--swaram-text-primary) !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 6px !important;
}}

div[data-testid="stTextInput"] input:focus {{
    border-color: var(--swaram-sonar-dot) !important;
    box-shadow: 0 0 10px var(--swaram-accent-glow) !important;
}}

div[data-baseweb="select"] > div {{
    background-color: var(--swaram-select-bg) !important;
    border: 1px solid var(--swaram-surface-border) !important;
    color: var(--swaram-text-primary) !important;
}}

div[data-baseweb="select"] * {{
    color: var(--swaram-text-primary) !important;
}}

div[data-baseweb="popover"], div[data-baseweb="menu"], ul[role="listbox"] {{
    background-color: var(--swaram-select-bg) !important;
    border: 1px solid var(--swaram-surface-border) !important;
}}

li[role="option"] {{
    color: var(--swaram-text-primary) !important;
}}

li[role="option"]:hover, li[aria-selected="true"] {{
    background: rgba(99, 102, 241, 0.16) !important;
}}

[data-testid="stRadio"] label,
[data-testid="stRadio"] div,
[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {{
    color: var(--swaram-text-primary) !important;
}}

/* Sidebar Inspector */
section[data-testid="stSidebar"] {{
    background: var(--swaram-sidebar-bg) !important;
    border-right: 1px solid var(--swaram-surface-border) !important;
    backdrop-filter: blur(12px) !important;
}}

section[data-testid="stSidebar"] * {{
    color: var(--swaram-text-primary);
}}

section[data-testid="stSidebar"] [data-testid="stSlider"] label,
section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
    color: var(--swaram-text-primary) !important;
}}

/* =========================================================================
   MULTILINGUAL COGNITION STUDIO: High-Visibility Script Switcher Bar
   ========================================================================= */

.lang-studio-banner {{
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.14), rgba(16, 185, 129, 0.08), rgba(236, 72, 153, 0.10)) !important;
    border: 1px solid var(--swaram-surface-border) !important;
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
    color: var(--swaram-text-primary) !important;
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
    background: var(--swaram-badge-bg) !important;
    color: var(--swaram-badge-color) !important;
    border: 1px solid var(--swaram-badge-border) !important;
    border-radius: 9999px !important;
    padding: 0.3rem 0.9rem !important;
    box-shadow: 0 0 16px var(--swaram-accent-glow) !important;
    animation: lang-pulse 2.5s infinite ease-in-out !important;
}}

@keyframes lang-pulse {{
    0%, 100% {{ box-shadow: 0 0 12px var(--swaram-accent-glow); }}
    50% {{ box-shadow: 0 0 22px var(--swaram-accent-glow-hover); border-color: rgba(168, 85, 247, 0.9); }}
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
}}

div[class*="st-key-lang_btn_"] > button p {{
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    white-space: nowrap !important;
}}

div.st-key-lang_btn_en > button {{
    background: rgba(99, 102, 241, 0.08) !important;
    border: 1px solid rgba(99, 102, 241, 0.45) !important;
    color: #A5B4FC !important;
}}
div.st-key-lang_btn_hi > button {{
    background: rgba(245, 158, 11, 0.08) !important;
    border: 1px solid rgba(245, 158, 11, 0.45) !important;
    color: #FCD34D !important;
}}
div.st-key-lang_btn_kn > button {{
    background: rgba(239, 68, 68, 0.08) !important;
    border: 1px solid rgba(239, 68, 68, 0.45) !important;
    color: #FCA5A5 !important;
}}
div.st-key-lang_btn_es > button {{
    background: rgba(249, 115, 22, 0.08) !important;
    border: 1px solid rgba(249, 115, 22, 0.45) !important;
    color: #FDBA74 !important;
}}
div.st-key-lang_btn_de > button {{
    background: rgba(16, 185, 129, 0.08) !important;
    border: 1px solid rgba(16, 185, 129, 0.45) !important;
    color: #6EE7B7 !important;
}}
div.st-key-lang_btn_ja > button {{
    background: rgba(236, 72, 153, 0.08) !important;
    border: 1px solid rgba(236, 72, 153, 0.45) !important;
    color: #F472B6 !important;
}}
div.st-key-lang_btn_sw > button {{
    background: rgba(6, 182, 212, 0.08) !important;
    border: 1px solid rgba(6, 182, 212, 0.45) !important;
    color: #67E8F9 !important;
}}
div.st-key-lang_btn_la > button {{
    background: rgba(168, 85, 247, 0.08) !important;
    border: 1px solid rgba(168, 85, 247, 0.45) !important;
    color: #D8B4FE !important;
}}

div[class*="st-key-lang_btn_"] > button[kind="primary"],
div[class*="st-key-lang_btn_"] > button[data-testid="baseButton-primary"] {{
    background: var(--swaram-accent-gradient) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px var(--swaram-accent-glow), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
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

@media (max-width: 768px) {{
    .sonar-hero-headline {{
        font-size: 2.25rem;
    }}
    .sonar-hero-subline {{
        font-size: 0.95rem;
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
