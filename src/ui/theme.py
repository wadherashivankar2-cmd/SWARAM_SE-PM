"""
SWARAM // Design System & Midnight Terminal Theme Module.
Encapsulates typography, translucent glass panels, tactile buttons, and editorial layouts.
"""

from typing import Any, Dict, List
import streamlit as st

THEME_CSS = r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500;600;700&family=Inter:wght@300;400;500;600;700;800&display=swap');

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
    padding: 2.25rem 1rem 1.75rem 1rem;
    margin-bottom: 1.5rem;
}

.sonar-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #A5B4FC;
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.28);
    padding: 0.35rem 0.95rem;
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
    max-width: 640px;
    margin: 0 auto;
}

/* Translucent Dark Glass Surface Containers */
.terminal-card,
.chapter-card,
.telemetry-card,
.metric-tile,
.transcript-card,
.inflection-card,
.deck-card,
[data-testid="stExpander"],
[data-testid="stFileUploader"] section,
div[data-testid="stFileUploadDropzone"] {
    background: rgba(9, 9, 9, 0.78) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(247, 249, 250, 0.12) !important;
    border-radius: 10px;
}

.terminal-card,
.chapter-card {
    padding: 1.25rem 1.5rem;
    margin-bottom: 1rem;
    transition: border-color 0.2s ease, box-shadow 0.2s ease, transform 0.2s ease;
}

.terminal-card:hover,
.chapter-card:hover,
.telemetry-card:hover,
.metric-tile:hover,
.inflection-card:hover {
    border-color: rgba(99, 102, 241, 0.45) !important;
    box-shadow: 0 8px 24px rgba(99, 102, 241, 0.08) !important;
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
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #9CA3AF;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(247, 249, 250, 0.1);
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    display: inline-block;
}

.timestamp-badge {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.78rem;
    letter-spacing: 0.12em;
    color: #818CF8;
    background: rgba(99, 102, 241, 0.08);
    border: 1px solid rgba(99, 102, 241, 0.35);
    padding: 0.25rem 0.6rem;
    border-radius: 4px;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
}

.emotion-pill {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.2rem 0.55rem;
    border-radius: 4px;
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

.emotion-pill-disgust {
    color: #8B5CF6;
    background: rgba(139, 92, 246, 0.08);
    border: 1px solid rgba(139, 92, 246, 0.3);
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
    margin-bottom: 0.65rem;
}

/* Metric Bar Container */
.metric-tile, .telemetry-card {
    padding: 1rem 1.25rem;
    border-radius: 8px;
}

.metric-label {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9CA3AF;
    margin-bottom: 0.3rem;
}

.metric-val {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 1.3rem;
    font-weight: 600;
    color: #F7F9FA;
}

/* Compact Signal Ribbon (Tier 1) */
.compact-ribbon-tile {
    background: rgba(12, 12, 16, 0.85) !important;
    backdrop-filter: blur(8px) !important;
    border: 1px solid rgba(247, 249, 250, 0.08) !important;
    border-radius: 8px !important;
    padding: 0.55rem 0.85rem !important;
    display: flex;
    flex-direction: column;
    justify-content: center;
    transition: border-color 0.18s ease;
}
.compact-ribbon-tile:hover {
    border-color: rgba(99, 102, 241, 0.35) !important;
}
.compact-ribbon-label {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.62rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #9CA3AF;
    margin-bottom: 0.2rem;
}
.compact-ribbon-val {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 1.05rem;
    font-weight: 600;
    color: #F7F9FA;
}

/* Highlighted Editorial Hero (Tier 2) */
.editorial-brief-hero {
    background: linear-gradient(145deg, rgba(18, 18, 28, 0.92), rgba(9, 9, 12, 0.95)) !important;
    border: 1px solid rgba(139, 92, 246, 0.35) !important;
    border-left: 3px solid #8B5CF6 !important;
    border-radius: 12px !important;
    padding: 1.6rem 2rem !important;
    margin-top: 1.25rem !important;
    margin-bottom: 2rem !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45) !important;
}
.brief-bullet-item {
    display: flex;
    align-items: flex-start;
    gap: 1rem;
    margin-bottom: 1rem;
}
.brief-bullet-item:last-child {
    margin-bottom: 0;
}
.brief-bullet-pill {
    background: rgba(99, 102, 241, 0.18);
    border: 1px solid rgba(139, 92, 246, 0.45);
    color: #C4B5FD;
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-weight: 700;
    font-size: 0.78rem;
    padding: 0.2rem 0.65rem;
    border-radius: 6px;
    flex-shrink: 0;
    margin-top: 0.25rem;
}
.brief-bullet-text {
    font-size: 1.02rem;
    line-height: 1.7;
    color: #F7F9FA;
}

/* Editorial Chapter Cards */
.editorial-chapter-card {
    background: rgba(13, 13, 18, 0.88) !important;
    border: 1px solid rgba(247, 249, 250, 0.1) !important;
    border-radius: 12px !important;
    padding: 1.5rem 1.75rem !important;
    margin-bottom: 1.5rem !important;
    backdrop-filter: blur(10px) !important;
    transition: all 0.2s ease !important;
}
.editorial-chapter-card:hover {
    border-color: rgba(99, 102, 241, 0.45) !important;
    box-shadow: 0 8px 24px rgba(99, 102, 241, 0.1) !important;
}
.editorial-chapter-title {
    font-size: 1.35rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.35;
    margin: 0.4rem 0 0.75rem 0;
}
.editorial-chapter-text {
    font-size: 1.02rem;
    line-height: 1.7;
    color: #E5E7EB;
    margin-bottom: 0.75rem;
}

.hero-sub {
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: #9CA3AF;
}

/* =========================================================================
   INTERACTIVE BUTTONS: 21st.dev SonarGrid Tactical Design System
   ========================================================================= */

/* 1. Base Sizing & Monospace Typography (All stButton and stDownloadButton) */
div[data-testid="stButton"] > button,
div[data-testid="stDownloadButton"] > button,
div.stButton > button,
div.stDownloadButton > button {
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
}

div[data-testid="stButton"] > button p,
div[data-testid="stDownloadButton"] > button p,
div.stButton > button p,
div.stDownloadButton > button p {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.15em !important;
    text-transform: uppercase !important;
    margin: 0 !important;
}

/* 2. Primary CTA (ANALYZE AUDIO STREAM - kind="primary") */
button[kind="primary"],
div[data-testid="stButton"] > button[kind="primary"],
div[data-testid="stButton"] > button[data-testid="baseButton-primary"],
div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.22) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 8px 28px rgba(99, 102, 241, 0.38) !important;
}

button[kind="primary"]:hover,
div[data-testid="stButton"] > button[kind="primary"]:hover,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:hover,
div.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.35), 0 12px 36px rgba(139, 92, 246, 0.55) !important;
    filter: brightness(1.08) !important;
    border-color: rgba(255, 255, 255, 0.35) !important;
    color: #FFFFFF !important;
}

button[kind="primary"]:active,
div[data-testid="stButton"] > button[kind="primary"]:active,
div[data-testid="stButton"] > button[data-testid="baseButton-primary"]:active,
div.stButton > button[kind="primary"]:active {
    transform: translateY(0px) scale(0.985) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.2), 0 4px 16px rgba(99, 102, 241, 0.4) !important;
}

/* 3. Secondary & Export Buttons (LOAD SAMPLE, DOWNLOAD JSON, DOWNLOAD NOTES) */
button[kind="secondary"],
div[data-testid="stButton"] > button[kind="secondary"],
div[data-testid="stButton"] > button[data-testid="baseButton-secondary"],
div.stButton > button[kind="secondary"],
div[data-testid="stDownloadButton"] > button,
div.stDownloadButton > button {
    background: rgba(15, 15, 20, 0.78) !important;
    backdrop-filter: blur(10px) !important;
    -webkit-backdrop-filter: blur(10px) !important;
    color: #F7F9FA !important;
    border: 1px solid rgba(99, 102, 241, 0.35) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06) !important;
}

button[kind="secondary"]:hover,
div[data-testid="stButton"] > button[kind="secondary"]:hover,
div[data-testid="stButton"] > button[data-testid="baseButton-secondary"]:hover,
div.stButton > button[kind="secondary"]:hover,
div[data-testid="stDownloadButton"] > button:hover,
div.stDownloadButton > button:hover {
    transform: translateY(-2px) !important;
    background: rgba(99, 102, 241, 0.14) !important;
    border-color: #8B5CF6 !important;
    box-shadow: 0 8px 24px rgba(99, 102, 241, 0.22) !important;
    color: #FFFFFF !important;
}

button[kind="secondary"]:active,
div[data-testid="stButton"] > button[kind="secondary"]:active,
div[data-testid="stButton"] > button[data-testid="baseButton-secondary"]:active,
div.stButton > button[kind="secondary"]:active,
div[data-testid="stDownloadButton"] > button:active,
div.stDownloadButton > button:active {
    transform: translateY(0px) scale(0.985) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04), 0 2px 8px rgba(99, 102, 241, 0.15) !important;
}

/* 4. File Uploader Browse Button */
[data-testid="stFileUploader"] button,
div[data-testid="stFileUploadDropzone"] button,
section[data-testid="stFileUploadDropzone"] button {
    min-height: 44px !important;
    padding: 0.6rem 1.25rem !important;
    border-radius: 8px !important;
    background: rgba(99, 102, 241, 0.14) !important;
    border: 1px solid rgba(99, 102, 241, 0.4) !important;
    color: #F7F9FA !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.08) !important;
    transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
}

[data-testid="stFileUploader"] button:hover,
div[data-testid="stFileUploadDropzone"] button:hover,
section[data-testid="stFileUploadDropzone"] button:hover {
    background: rgba(99, 102, 241, 0.25) !important;
    border-color: #8B5CF6 !important;
    box-shadow: 0 4px 16px rgba(99, 102, 241, 0.25) !important;
    color: #FFFFFF !important;
}

[data-testid="stFileUploader"] button:active,
div[data-testid="stFileUploadDropzone"] button:active,
section[data-testid="stFileUploadDropzone"] button:active {
    transform: scale(0.985) !important;
}

/* Play Chapter Button within card */
.play-chapter-btn {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: rgba(99, 102, 241, 0.12);
    border: 1px solid rgba(99, 102, 241, 0.35);
    color: #C7D2FE;
    font-family: 'SF Mono', 'Fira Code', monospace;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.3rem 0.75rem;
    border-radius: 4px;
    cursor: pointer;
    transition: all 0.18s ease;
}

.play-chapter-btn:hover {
    background: rgba(99, 102, 241, 0.25);
    border-color: #818CF8;
    color: #FFFFFF;
    box-shadow: 0 0 12px rgba(99, 102, 241, 0.35);
    transform: translateY(-1px);
}

/* Segmented Control / Radio Pill styling */
div[data-testid="stRadio"] > div[role="radiogroup"] {
    background: rgba(15, 15, 20, 0.78) !important;
    backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(99, 102, 241, 0.28) !important;
    border-radius: 8px !important;
    padding: 0.25rem !important;
    gap: 0.35rem !important;
}

div[data-testid="stRadio"] label {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.74rem !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    color: #9CA3AF !important;
}

/* Status Block telemetry */
div[data-testid="stStatusWidget"] {
    background: rgba(15, 15, 20, 0.85) !important;
    backdrop-filter: blur(10px) !important;
    border: 1px solid rgba(99, 102, 241, 0.35) !important;
    border-radius: 8px !important;
}

/* Expander styling */
[data-testid="stExpander"] summary {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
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
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
    border-radius: 6px !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color: #6366F1 !important;
    box-shadow: 0 0 10px rgba(99, 102, 241, 0.35) !important;
}

/* =========================================================================
   MULTILINGUAL COGNITION STUDIO: High-Visibility Script Switcher Bar
   ========================================================================= */

.lang-studio-banner {
    background: linear-gradient(135deg, rgba(99, 102, 241, 0.14), rgba(16, 185, 129, 0.08), rgba(236, 72, 153, 0.10)) !important;
    border: 1px solid rgba(139, 92, 246, 0.45) !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
    margin-top: 1.5rem !important;
    margin-bottom: 0.85rem !important;
    backdrop-filter: blur(12px) !important;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35) !important;
}

.lang-studio-header {
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 0.75rem !important;
}

.lang-studio-title {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.84rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.14em !important;
    text-transform: uppercase !important;
    color: #E0E7FF !important;
    display: flex !important;
    align-items: center !important;
    gap: 0.5rem !important;
}

.lang-active-status-pill {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.74rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    text-transform: uppercase !important;
    background: rgba(99, 102, 241, 0.22) !important;
    color: #C4B5FD !important;
    border: 1px solid rgba(139, 92, 246, 0.6) !important;
    border-radius: 9999px !important;
    padding: 0.3rem 0.9rem !important;
    box-shadow: 0 0 16px rgba(139, 92, 246, 0.4) !important;
    animation: lang-pulse 2.5s infinite ease-in-out !important;
}

@keyframes lang-pulse {
    0%, 100% { box-shadow: 0 0 12px rgba(139, 92, 246, 0.35); }
    50% { box-shadow: 0 0 22px rgba(139, 92, 246, 0.7); border-color: rgba(168, 85, 247, 0.9); }
}

/* Base Quick-Switch Language Buttons (Row 1) */
div[class*="st-key-lang_btn_"] > button {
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
}

div[class*="st-key-lang_btn_"] > button p {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    white-space: nowrap !important;
}

/* 1. English (Indigo #6366F1) */
div.st-key-lang_btn_en > button {
    background: rgba(99, 102, 241, 0.08) !important;
    border: 1px solid rgba(99, 102, 241, 0.45) !important;
    color: #A5B4FC !important;
}
div.st-key-lang_btn_en > button:hover {
    background: rgba(99, 102, 241, 0.22) !important;
    border-color: #6366F1 !important;
    box-shadow: 0 0 16px rgba(99, 102, 241, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_en > button[kind="primary"],
div.st-key-lang_btn_en > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(99, 102, 241, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 2. Hindi (Saffron/Amber #F59E0B) */
div.st-key-lang_btn_hi > button {
    background: rgba(245, 158, 11, 0.08) !important;
    border: 1px solid rgba(245, 158, 11, 0.45) !important;
    color: #FCD34D !important;
}
div.st-key-lang_btn_hi > button:hover {
    background: rgba(245, 158, 11, 0.22) !important;
    border-color: #F59E0B !important;
    box-shadow: 0 0 16px rgba(245, 158, 11, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_hi > button[kind="primary"],
div.st-key-lang_btn_hi > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(245, 158, 11, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 3. Kannada (Red/Crimson #EF4444) */
div.st-key-lang_btn_kn > button {
    background: rgba(239, 68, 68, 0.08) !important;
    border: 1px solid rgba(239, 68, 68, 0.45) !important;
    color: #FCA5A5 !important;
}
div.st-key-lang_btn_kn > button:hover {
    background: rgba(239, 68, 68, 0.22) !important;
    border-color: #EF4444 !important;
    box-shadow: 0 0 16px rgba(239, 68, 68, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_kn > button[kind="primary"],
div.st-key-lang_btn_kn > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(239, 68, 68, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 4. Spanish (Orange #F97316) */
div.st-key-lang_btn_es > button {
    background: rgba(249, 115, 22, 0.08) !important;
    border: 1px solid rgba(249, 115, 22, 0.45) !important;
    color: #FDBA74 !important;
}
div.st-key-lang_btn_es > button:hover {
    background: rgba(249, 115, 22, 0.22) !important;
    border-color: #F97316 !important;
    box-shadow: 0 0 16px rgba(249, 115, 22, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_es > button[kind="primary"],
div.st-key-lang_btn_es > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(249, 115, 22, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 5. German (Emerald #10B981) */
div.st-key-lang_btn_de > button {
    background: rgba(16, 185, 129, 0.08) !important;
    border: 1px solid rgba(16, 185, 129, 0.45) !important;
    color: #6EE7B7 !important;
}
div.st-key-lang_btn_de > button:hover {
    background: rgba(16, 185, 129, 0.22) !important;
    border-color: #10B981 !important;
    box-shadow: 0 0 16px rgba(16, 185, 129, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_de > button[kind="primary"],
div.st-key-lang_btn_de > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(16, 185, 129, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 6. Japanese (Pink #EC4899) */
div.st-key-lang_btn_ja > button {
    background: rgba(236, 72, 153, 0.08) !important;
    border: 1px solid rgba(236, 72, 153, 0.45) !important;
    color: #F472B6 !important;
}
div.st-key-lang_btn_ja > button:hover {
    background: rgba(236, 72, 153, 0.22) !important;
    border-color: #EC4899 !important;
    box-shadow: 0 0 16px rgba(236, 72, 153, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_ja > button[kind="primary"],
div.st-key-lang_btn_ja > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #EC4899 0%, #DB2777 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(236, 72, 153, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 7. Swahili (Cyan #06B6D4) */
div.st-key-lang_btn_sw > button {
    background: rgba(6, 182, 212, 0.08) !important;
    border: 1px solid rgba(6, 182, 212, 0.45) !important;
    color: #67E8F9 !important;
}
div.st-key-lang_btn_sw > button:hover {
    background: rgba(6, 182, 212, 0.22) !important;
    border-color: #06B6D4 !important;
    box-shadow: 0 0 16px rgba(6, 182, 212, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_sw > button[kind="primary"],
div.st-key-lang_btn_sw > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #06B6D4 0%, #0891B2 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(6, 182, 212, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* 8. Latin (Purple #A855F7) */
div.st-key-lang_btn_la > button {
    background: rgba(168, 85, 247, 0.08) !important;
    border: 1px solid rgba(168, 85, 247, 0.45) !important;
    color: #D8B4FE !important;
}
div.st-key-lang_btn_la > button:hover {
    background: rgba(168, 85, 247, 0.22) !important;
    border-color: #A855F7 !important;
    box-shadow: 0 0 16px rgba(168, 85, 247, 0.45) !important;
    transform: translateY(-2px) !important;
}
div.st-key-lang_btn_la > button[kind="primary"],
div.st-key-lang_btn_la > button[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #A855F7 0%, #9333EA 100%) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: 1px solid rgba(255, 255, 255, 0.5) !important;
    box-shadow: 0 0 20px rgba(168, 85, 247, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
}

/* Row 2: Full Dropdown Styling */
div.st-key-lang_select_dropdown label {
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.72rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.12em !important;
    text-transform: uppercase !important;
    color: #9CA3AF !important;
    margin-bottom: 0.35rem !important;
}

div.st-key-lang_select_dropdown div[data-baseweb="select"] > div {
    background: rgba(13, 13, 18, 0.88) !important;
    border: 1px solid rgba(139, 92, 246, 0.35) !important;
    border-radius: 8px !important;
    color: #F7F9FA !important;
    font-family: 'SF Mono', 'Fira Code', monospace !important;
    font-size: 0.85rem !important;
}
div.st-key-lang_select_dropdown div[data-baseweb="select"] > div:hover {
    border-color: #8B5CF6 !important;
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.25) !important;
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


def inject_theme() -> None:
    """Inject global Midnight Terminal CSS into Streamlit DOM."""
    st.markdown(THEME_CSS, unsafe_allow_html=True)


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

