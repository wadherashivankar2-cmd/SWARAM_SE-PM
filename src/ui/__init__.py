"""
SWARAM // UI Package Public Interface.
Exposes design themes, canvas engine, custom audio player, and visual timeline components.
"""

from src.ui.theme import (
    THEME_CSS,
    format_timestamp,
    generate_executive_html_report,
    generate_formatted_markdown_notes,
    generate_formatted_txt_notes,
    get_emotion_pill_html,
    inject_theme,
    render_editorial_hero,
    render_neural_pipeline_strip,
)
from src.ui.sonar_grid import inject_sonar_grid, render_sonar_grid
from src.ui.sidebar import render_designer_sidebar
from src.ui.player import render_audio_player, render_compact_audio_strip, render_waveform_player
from src.ui.visuals import (
    assign_speaker_turns,
    detect_inflections,
    format_srt_timestamp,
    generate_srt_subtitles,
    render_action_bar,
    render_chapter_timeline,
    render_concept_network_svg,
    render_diagnostics_drawer,
    render_emotional_trajectory,
    render_executive_brief,
    render_export_buttons,
    render_fullscreen_notes_studio,
    render_inflection_radar,
    render_language_studio_bar,
    render_signal_ribbon,
    render_speech_dynamics,
    render_system_profiler,
    render_telemetry_bar,
    render_transcript_search,
)

__all__ = [
    "THEME_CSS",
    "inject_theme",
    "render_editorial_hero",
    "render_neural_pipeline_strip",
    "format_timestamp",
    "format_srt_timestamp",
    "generate_srt_subtitles",
    "get_emotion_pill_html",
    "generate_formatted_txt_notes",
    "generate_formatted_markdown_notes",
    "generate_executive_html_report",
    "inject_sonar_grid",
    "render_sonar_grid",
    "render_designer_sidebar",
    "render_audio_player",
    "render_compact_audio_strip",
    "render_waveform_player",
    "render_action_bar",
    "render_signal_ribbon",
    "render_diagnostics_drawer",
    "render_emotional_trajectory",
    "render_inflection_radar",
    "render_language_studio_bar",
    "render_fullscreen_notes_studio",
    "render_speech_dynamics",
    "render_executive_brief",
    "render_system_profiler",
    "render_telemetry_bar",
    "render_chapter_timeline",
    "render_transcript_search",
    "render_export_buttons",
    "render_concept_network_svg",
    "detect_inflections",
    "assign_speaker_turns",
]
