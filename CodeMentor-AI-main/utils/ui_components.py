"""
Custom UI Styling and Plotly Data Visualizations for CodeMentor AI.
Provides CSS stylesheets, metric cards, radar charts, and diff renderers.
"""

import difflib
from typing import List, Dict, Any, Optional
from core.quality_scorer import PillarScores

try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ImportError:
    STREAMLIT_AVAILABLE = False

try:
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False


def render_custom_css():
    """Injects high-end, responsive custom styling into the Streamlit app."""
    if not STREAMLIT_AVAILABLE:
        return
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        }

        code, pre, .stCodeBlock {
            font-family: 'JetBrains Mono', monospace !important;
        }

        /* Hero Banner Container */
        .hero-banner {
            background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4338ca 100%);
            border-radius: 16px;
            padding: 26px 32px;
            color: #ffffff;
            margin-bottom: 24px;
            box-shadow: 0 10px 25px -5px rgba(67, 56, 202, 0.3);
            border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .hero-title {
            font-size: 2.2rem;
            font-weight: 800;
            letter-spacing: -0.03em;
            margin: 0;
            background: linear-gradient(90deg, #ffffff, #c7d2fe);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .hero-desc {
            font-size: 1.05rem;
            color: #e0e7ff;
            margin-top: 8px;
            margin-bottom: 0;
            font-weight: 400;
            line-height: 1.5;
        }

        /* Metric Cards */
        .metric-card {
            background: #ffffff;
            border-radius: 14px;
            padding: 18px 20px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            transition: all 0.25s ease;
        }

        .dark-theme .metric-card {
            background: #1e293b;
            border-color: #334155;
        }

        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.08);
        }

        .metric-label {
            font-size: 0.85rem;
            font-weight: 600;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }

        .metric-value {
            font-size: 2rem;
            font-weight: 800;
            color: #0f172a;
            margin-top: 4px;
        }

        .metric-subtitle {
            font-size: 0.8rem;
            color: #94a3b8;
            margin-top: 2px;
        }

        /* Badges */
        .badge {
            display: inline-flex;
            align-items: center;
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }
        
        .badge-critical { background-color: #fee2e2; color: #991b1b; }
        .badge-high { background-color: #ffedd5; color: #9a3412; }
        .badge-medium { background-color: #fef3c7; color: #92400e; }
        .badge-low { background-color: #e0f2fe; color: #075985; }
        .badge-info { background-color: #f1f5f9; color: #475569; }
        .badge-success { background-color: #dcfce7; color: #166534; }

        /* Score Display Card */
        .score-hero-box {
            text-align: center;
            border-radius: 16px;
            padding: 24px;
            color: #ffffff;
            margin-bottom: 20px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def create_pillar_radar_chart(pillars: PillarScores) -> Optional[Any]:
    """Creates an interactive 5-pillar radar chart evaluating code quality."""
    if not PLOTLY_AVAILABLE:
        return None

    categories = [
        "🔒 Security",
        "🛠️ Maintainability",
        "📈 Low Complexity",
        "🎯 Reliability",
        "📖 Readability",
    ]
    scores = [
        pillars.security,
        pillars.maintainability,
        pillars.complexity,
        pillars.reliability,
        pillars.readability,
    ]
    # Close polygon
    categories.append(categories[0])
    scores.append(scores[0])

    fig = go.Figure()

    fig.add_trace(
        go.Scatterpolar(
            r=scores,
            theta=categories,
            fill="toself",
            fillcolor="rgba(79, 70, 229, 0.25)",
            line=dict(color="#4F46E5", width=3),
            marker=dict(size=8, color="#4338CA"),
            name="Score (0-100)",
        )
    )

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10),
                gridcolor="rgba(148, 163, 184, 0.2)",
            ),
            angularaxis=dict(
                tickfont=dict(size=12, family="Plus Jakarta Sans", weight="bold"),
                gridcolor="rgba(148, 163, 184, 0.2)",
            ),
        ),
        margin=dict(l=40, r=40, t=30, b=30),
        height=340,
        showlegend=False,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def create_complexity_chart(functions_complexity: List[Any]) -> Optional[Any]:
    """Generates a bar chart visualizing complexity distribution across functions."""
    if not PLOTLY_AVAILABLE or not functions_complexity:
        return None

    names = [f.name for f in functions_complexity[:12]]  # Top 12 functions
    values = [f.complexity for f in functions_complexity[:12]]
    ranks = [f.rank for f in functions_complexity[:12]]

    color_map = {
        "A": "#10B981",  # Green
        "B": "#3B82F6",  # Blue
        "C": "#F59E0B",  # Yellow/Orange
        "D": "#EF4444",  # Red
        "E": "#DC2626",  # Dark Red
        "F": "#7F1D1D",  # Maroon
    }
    colors = [color_map.get(r, "#64748B") for r in ranks]

    fig = go.Figure(
        data=[
            go.Bar(
                x=names,
                y=values,
                marker=dict(color=colors, line=dict(width=1, color="rgba(0,0,0,0.1)")),
                text=[f"Rank: {r} (CC: {v})" for r, v in zip(ranks, values)],
                textposition="auto",
            )
        ]
    )

    fig.update_layout(
        title=dict(text="Cyclomatic Complexity per Function / Block", font=dict(size=14, weight="bold")),
        xaxis=dict(title="Function Name", tickangle=-30),
        yaxis=dict(title="Complexity (CC)", rangemode="tozero"),
        margin=dict(l=40, r=20, t=40, b=60),
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def render_metric_card(label: str, value: Any, subtitle: str = "", help_text: Optional[str] = None):
    """Renders a styled metric card inside a Streamlit column."""
    if not STREAMLIT_AVAILABLE:
        return
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_badge(text: str, severity: str = "info") -> str:
    """Generates HTML markup for a styled severity badge."""
    sev_class = f"badge-{severity.lower()}"
    return f'<span class="badge {sev_class}">{text}</span>'


def render_diff_view(original_code: str, refactored_code: str, language: str = "python") -> str:
    """Produces a side-by-side or unified diff comparison."""
    orig_lines = original_code.splitlines(keepends=True)
    ref_lines = refactored_code.splitlines(keepends=True)

    diff = list(
        difflib.unified_diff(
            orig_lines,
            ref_lines,
            fromfile="Original Code",
            tofile="Refactored Code (CodeMentor AI)",
            n=3,
        )
    )

    if not diff:
        return "No textual differences detected between original and refactored code."

    return "".join(diff)
