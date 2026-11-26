"""
Configuration settings for CodeMentor AI.
Defines constants, supported languages, scoring weights, and model presets.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# App Metadata
APP_NAME = "CodeMentor AI"
APP_SUBTITLE = "AI-Powered Code Reviewer & Quality Auditor"
APP_VERSION = "2.0.0"
AUTHOR = "Final Year B.Tech IT Project"

# Gemini API Defaults
DEFAULT_GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
AVAILABLE_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-image",
    "gemini-2.5-flash-lite",
    "gemini-2.5-pro",
    "gemini-3-pro-image",
    "gemini-3.1-flash-image",
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-image",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-4-argon",
    "gemini-4-carbon",
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "gemini-embedding-001",
    "gemini-embedding-2",
    "gemini-nano-banana-2.1",
    "gemini-omni-flash-preview",
]

# Supported Programming Languages
SUPPORTED_LANGUAGES = {
    "Python": {
        "extension": ".py",
        "ace_mode": "python",
        "has_ast": True,
        "radon_supported": True,
        "icon": "🐍",
    },
    "JavaScript": {
        "extension": ".js",
        "ace_mode": "javascript",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🟨",
    },
    "TypeScript": {
        "extension": ".ts",
        "ace_mode": "typescript",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🔷",
    },
    "Java": {
        "extension": ".java",
        "ace_mode": "java",
        "has_ast": False,
        "radon_supported": False,
        "icon": "☕",
    },
    "C++": {
        "extension": ".cpp",
        "ace_mode": "c_cpp",
        "has_ast": False,
        "radon_supported": False,
        "icon": "⚙️",
    },
    "C": {
        "extension": ".c",
        "ace_mode": "c_cpp",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🔧",
    },
    "Go": {
        "extension": ".go",
        "ace_mode": "golang",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🐹",
    },
    "Rust": {
        "extension": ".rs",
        "ace_mode": "rust",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🦀",
    },
    "PHP": {
        "extension": ".php",
        "ace_mode": "php",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🐘",
    },
    "SQL": {
        "extension": ".sql",
        "ace_mode": "sql",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🗄️",
    },
    "HTML / CSS": {
        "extension": ".html",
        "ace_mode": "html",
        "has_ast": False,
        "radon_supported": False,
        "icon": "🌐",
    },
}

# Editor Themes
EDITOR_THEMES = [
    "monokai",
    "github",
    "twilight",
    "solarized_dark",
    "solarized_light",
    "dracula",
    "terminal",
    "tomorrow_night_eighties"
]

# Quality Scoring Thresholds & Letter Grades
GRADE_THRESHOLDS = [
    (95, "A+", "#10B981", "Exceptional Code Quality"),
    (85, "A",  "#059669", "Excellent Quality – Production Ready"),
    (70, "B",  "#3B82F6", "Good Quality – Minor Improvements Needed"),
    (50, "C",  "#F59E0B", "Fair Quality – Refactoring Recommended"),
    (35, "D",  "#EF4444", "Poor Quality – Needs Significant Rework"),
    (0,  "F",  "#991B1B", "Critical Quality – Major Bugs / Vulnerabilities"),
]

# Cyclomatic Complexity Grades (Radon Standard)
COMPLEXITY_RANKS = {
    (1, 5): ("A", "Low risk, simple block", "#10B981"),
    (6, 10): ("B", "Low risk, well-structured", "#3B82F6"),
    (11, 20): ("C", "Moderate risk, complex", "#F59E0B"),
    (21, 30): ("D", "High risk, more complex", "#EF4444"),
    (31, 40): ("E", "Very high risk, unstable", "#DC2626"),
    (41, float("inf")): ("F", "Extremely high risk, untestable", "#7F1D1D"),
}

# Maintainability Index Categories
MI_RANKS = {
    (80, 100): ("A", "Highly Maintainable", "#10B981"),
    (65, 79):  ("B", "Moderately Maintainable", "#F59E0B"),
    (0, 64):   ("C", "Difficult to Maintain", "#EF4444"),
}

# Scoring Weights for 0-100 Calculation
SCORE_WEIGHTS = {
    "syntax_cleanliness": 25,
    "security": 25,
    "complexity": 20,
    "maintainability": 15,
    "best_practices": 15,
}
