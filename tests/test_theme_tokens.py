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
                "color_a": "#090A0F",
                "color_b": "#131622",
                "color_b_border": "#1F2437",
                "color_c": "#6366F1",
                "color_c_glow": "rgba(99, 102, 241, 0.22)",
                "text_primary": "#F8FAFC",
                "text_muted": "#94A3B8",
            },
            "light": {
                "color_a": "#F6F5F0",
                "color_b": "#FFFFFF",
                "color_b_border": "#E2E0D8",
                "color_c": "#2563EB",
                "color_c_glow": "rgba(37, 99, 235, 0.22)",
                "text_primary": "#0F172A",
                "text_muted": "#475569",
            },
            "vibrant": {
                "color_a": "#0D0914",
                "color_b": "#191226",
                "color_b_border": "#2D2142",
                "color_c": "#F43F5E",
                "color_c_glow": "rgba(244, 63, 94, 0.22)",
                "text_primary": "#FFF1F2",
                "text_muted": "#CBD5E1",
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

    def test_sonar_grid_defaults(self):
        self.assertIn("#090A0F", SONAR_GRID_HTML)
        self.assertIn("#6366F1", SONAR_GRID_HTML)
        self.assertIn("0.18", SONAR_GRID_HTML)

    def test_player_alias(self):
        self.assertIs(render_audio_player, render_waveform_player)


if __name__ == "__main__":
    unittest.main()

