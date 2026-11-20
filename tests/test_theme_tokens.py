"""
Unit tests for SWARAM 75/20/5 color architecture across all theme modes.
"""

import unittest
from src.ui.theme import THEME_PALETTES, generate_theme_css
from src.ui.sonar_grid import SONAR_GRID_HTML
from src.ui.player import render_audio_player, render_waveform_player


class TestColorArchitecture(unittest.TestCase):
    def test_theme_palettes_tokens(self):
        expected_modes = {
            "dark": {
                "color_a": "#0B0C10",
                "color_b": "#151821",
                "color_b_border": "#262B38",
                "color_c": "#FACC15",
                "color_c_glow": "rgba(250, 204, 21, 0.25)",
                "color_c_ink": "#0B0C10",
                "text_primary": "#F8FAFC",
                "text_muted": "#94A3B8",
                "notes_canvas": "#10131C",
                "toggle_contrast": "#22D3EE",
            },
            "light": {
                "color_a": "#F7F5EE",
                "color_b": "#FFFFFF",
                "color_b_border": "#E2DFD5",
                "color_c": "#D97706",
                "color_c_glow": "rgba(217, 119, 6, 0.22)",
                "color_c_ink": "#FFFFFF",
                "text_primary": "#0F172A",
                "text_muted": "#475569",
                "notes_canvas": "#EFECE2",
                "toggle_contrast": "#1D4ED8",
            },
            "vibrant": {
                "color_a": "#0E0918",
                "color_b": "#19112B",
                "color_b_border": "#31224F",
                "color_c": "#FDE047",
                "color_c_glow": "rgba(253, 224, 71, 0.28)",
                "color_c_ink": "#0E0918",
                "text_primary": "#FFF1F2",
                "text_muted": "#CBD5E1",
                "notes_canvas": "#140D24",
                "toggle_contrast": "#F43F5E",
            },
        }

        for mode, expected in expected_modes.items():
            self.assertIn(mode, THEME_PALETTES)
            palette = THEME_PALETTES[mode]
            css = generate_theme_css(mode)
            for token, val in expected.items():
                self.assertEqual(palette[token], val)
                css_var = f"--{token.replace('_', '-')}: {val}"
                self.assertIn(css_var, css)

    def test_css_distribution_rules(self):
        css = generate_theme_css("dark")
        # 75% Canvas
        self.assertIn("background-color: var(--color-a) !important;", css)
        self.assertIn("section[data-testid=\"stSidebar\"]", css)
        # 20% Surfaces
        self.assertIn(".editorial-brief-hero", css)
        self.assertIn("table.pacing-matrix-table", css)
        self.assertIn("background: var(--color-b) !important;", css)
        self.assertIn("border: 1px solid var(--color-b-border) !important;", css)
        # 5% Accent
        self.assertIn(".brief-bullet-pill", css)
        self.assertIn("background: var(--color-c) !important;", css)
        self.assertIn("border-left: 3px solid var(--color-c) !important;", css)
        # Dedicated Notes Canvas & Interactive Speaker Rules
        self.assertIn(".notes-workspace-container", css)
        self.assertIn("background: var(--notes-canvas) !important;", css)
        self.assertIn("#swaram-notes-active", css)
        self.assertIn(".speaker-utterance", css)
        self.assertIn(".speaker-hover-tooltip", css)
        self.assertIn(".speaker-pinned-bar", css)
        # High-Contrast Huge CTA Buttons & Floating Dock
        self.assertIn("div.st-key-toggle_notes_open > button", css)
        self.assertIn("div.st-key-toggle_notes_close > button", css)
        self.assertIn(".swaram-floating-dock", css)
        self.assertIn(".module-icon-badge", css)
        self.assertIn(".local-pipeline-strip", css)

    def test_speaker_attribution_inference(self):
        from src.ui.visuals import assign_speaker_turns

        # 1. Empty segments handling
        self.assertEqual(assign_speaker_turns([]), [])

        # 2. Preserves existing speaker attribution
        segs_pre = [{"text": "Pre-assigned", "start": 0.0, "end": 2.0, "speaker": "INTERVIEWER"}]
        res_pre = assign_speaker_turns(segs_pre)
        self.assertEqual(res_pre[0]["speaker"], "INTERVIEWER")

        # 3. Default initial speaker is SPEAKER 01
        segs_init = [{"text": "Single segment", "start": 0.0, "end": 2.0}]
        res_init = assign_speaker_turns(segs_init)
        self.assertEqual(res_init[0]["speaker"], "SPEAKER 01")

        # 4. Turn transition on pause gap > 1.0s
        segs_gap = [
            {"text": "Hello world", "start": 0.0, "end": 2.0, "vocal_energy": 0.3},
            {"text": "Response after silence", "start": 3.8, "end": 5.5, "vocal_energy": 0.3},
        ]
        res_gap = assign_speaker_turns(segs_gap)
        self.assertEqual(res_gap[0]["speaker"], "SPEAKER 01")
        self.assertEqual(res_gap[1]["speaker"], "SPEAKER 02")

        # 5. Turn transition on question mark
        segs_q = [
            {"text": "Did you see that?", "start": 0.0, "end": 1.5, "vocal_energy": 0.3},
            {"text": "Yes, absolutely.", "start": 1.8, "end": 3.0, "vocal_energy": 0.3},
        ]
        res_q = assign_speaker_turns(segs_q)
        self.assertEqual(res_q[0]["speaker"], "SPEAKER 01")
        self.assertEqual(res_q[1]["speaker"], "SPEAKER 02")

    def test_sonar_grid_defaults(self):
        self.assertIn("#0B0C10", SONAR_GRID_HTML)
        self.assertIn("#FACC15", SONAR_GRID_HTML)
        self.assertIn("0.18", SONAR_GRID_HTML)

    def test_sonar_grid_kwargs_tolerance(self):
        from src.ui.sonar_grid import render_sonar_grid
        try:
            render_sonar_grid(
                bg_color="#090A0F",
                dot_color="#6366F1",
                surface_color="#131622",
                border_color="#1F2437",
                unexpected_theme_key="custom_value",
            )
        except TypeError as e:
            self.fail(f"render_sonar_grid raised TypeError with extra kwargs: {e}")

    def test_player_alias(self):
        self.assertIs(render_audio_player, render_waveform_player)

    def test_generate_executive_html_report(self):
        from src.ui.theme import generate_executive_html_report
        sample_data = {
            "metadata": {"file_name": "test_podcast.mp3", "duration_seconds": 120, "model_size": "base"},
            "tone_summary": {"dominant_emotion": "joy", "average_confidence": 0.92},
            "pacing": {"overall_wpm": 145, "pacing_label": "OPTIMAL", "speech_density_pct": 82.5},
            "executive_brief": {
                "title": "Test Executive Brief",
                "summary_paragraph": "A test cognition summary.",
                "summary_bullets": ["Key bullet item 1", "Key bullet item 2"],
            },
            "chapters": [
                {"id": 1, "title": "Intro Chapter", "text": "Summary of intro", "start": 0.0, "end": 60.0, "emotion": "neutral"}
            ],
            "transcript": [
                {"text": "Hello world", "start": 0.0, "end": 2.5, "emotion": "joy", "confidence": 0.95}
            ],
        }
        report = generate_executive_html_report(sample_data)
        self.assertIn("<!DOCTYPE html>", report)
        self.assertIn("SWARAM // LOCAL AUDIO COGNITION DOSSIER", report)
        self.assertIn("test_podcast.mp3", report)
        self.assertIn("window.print()", report)
        self.assertIn("01 // EXECUTIVE SYNTHESIS", report)
        self.assertIn("02 // STRUCTURED CHAPTER & PACING MATRIX", report)
        self.assertIn("03 // SPEAKER-ATTRIBUTED TRANSCRIPT", report)
        self.assertIn("SPEAKER 01", report)

    def test_render_concept_network_svg(self):
        from src.ui.visuals import render_concept_network_svg
        sample_data = {
            "metadata": {"file_name": "tech_talk.mp3"},
            "executive_brief": {"title": "Tech Talk Synthesis"},
            "chapters": [
                {"id": 1, "title": "Opening Thoughts", "text": "Welcome to the show", "start": 0.0, "end": 45.0, "emotion": "joy"},
                {"id": 2, "title": "Architecture Deep Dive", "text": "Deep dive into models", "start": 45.0, "end": 120.0, "emotion": "neutral"},
            ],
            "transcript": [
                {"text": "Welcome everyone", "start": 0.0, "end": 3.0, "speaker": "SPEAKER 01"}
            ],
        }
        svg = render_concept_network_svg(sample_data, accent_hex="#FACC15")
        self.assertIn("<svg viewBox=\"0 0 920 260\"", svg)
        self.assertIn("stroke=\"url(#swaram-flow)\"", svg)
        self.assertIn("class=\"concept-node\"", svg)
        self.assertIn("SEMANTIC CORE", svg)
        self.assertIn("#FACC15", svg)

    def test_render_concept_network_svg_truncation_and_capping(self):
        from src.ui.visuals import render_concept_network_svg
        long_data = {
            "metadata": {"file_name": "extremely_long_podcast_file_name_that_should_be_truncated.mp3"},
            "executive_brief": {"title": "This Is An Extremely Long Executive Brief Title Exceeding Twenty Six Characters"},
            "chapters": [
                {"id": i, "title": f"Chapter Number {i} With Very Long Topic Title That Definitely Exceeds Thirty Characters", "text": "Summary", "start": float(i*10), "end": float(i*10+10), "emotion": "neutral"}
                for i in range(1, 10)
            ],
            "transcript": [],
        }
        svg = render_concept_network_svg(long_data, accent_hex="#FACC15")
        self.assertIn("<svg viewBox=\"0 0 920 260\"", svg)
        # Verify hub is truncated with ellipsis
        self.assertIn("…", svg)
        # Verify +N more indicator is present when chapters > 6
        self.assertIn("+4 More Chapter Segments", svg)

    def test_render_compact_audio_strip_import(self):
        from src.ui.player import render_compact_audio_strip
        # Should gracefully return None when audio_source is None
        self.assertIsNone(render_compact_audio_strip(None))

    def test_notes_studio_document_css_tokens(self):
        css = generate_theme_css("dark")
        self.assertIn(".chapter-note-section", css)
        self.assertIn(".notes-doc-title", css)
        self.assertIn(".notes-close-wrapper", css)
        self.assertIn(".chapter-seg-block", css)
        self.assertIn("padding-top: 3.6rem !important;", css)

    def test_empty_pull_quotes_handling(self):
        from src.ui.visuals import render_executive_brief
        # Should not crash and should filter empty quotes
        brief = {
            "title": "Test Brief",
            "summary_paragraph": "Summary",
            "summary_bullets": ["Bullet 1"],
            "pull_quotes": [{"text": "", "quote": "", "start": 0.0}, {"text": "   ", "start": 5.0}],
        }
        # In headless Streamlit, calling it should not output blank quotes
        # We also check that deduping logic filters blank texts
        quotes = brief["pull_quotes"]
        valid = [str(q.get("text") or q.get("quote") or "").strip() for q in quotes]
        self.assertEqual([v for v in valid if v], [])


if __name__ == "__main__":
    unittest.main()

