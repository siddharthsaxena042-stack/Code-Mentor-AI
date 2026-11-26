"""
Utility functions and UI presentation components for CodeMentor AI.
"""

from .language_detector import detect_language_from_code, get_language_meta
from .sample_snippets import SAMPLE_SNIPPETS
from .ui_components import (
    render_custom_css,
    create_pillar_radar_chart,
    create_complexity_chart,
    render_metric_card,
    render_badge,
    render_diff_view,
)

__all__ = [
    "detect_language_from_code",
    "get_language_meta",
    "SAMPLE_SNIPPETS",
    "render_custom_css",
    "create_pillar_radar_chart",
    "create_complexity_chart",
    "render_metric_card",
    "render_badge",
    "render_diff_view",
]
