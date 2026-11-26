"""
Language Detector & Configuration Resolver.
Identifies programming languages and configures syntax highlight presets.
"""

import re
from typing import Dict, Any
from config import SUPPORTED_LANGUAGES


def detect_language_from_code(code: str) -> str:
    """
    Heuristically detects programming language from code keywords if unknown.
    """
    if not code or not code.strip():
        return "Python"

    # Common signature checks
    if re.search(r"\b(def\s+\w+\(|import\s+\w+|from\s+\w+\s+import|class\s+\w+:|elif\s+:|print\()", code):
        return "Python"
    if re.search(r"\b(console\.log|const\s+\w+\s*=|let\s+\w+\s*=|function\s*\w*\(|import\s+.*\s+from\s+['\"])", code):
        return "JavaScript"
    if re.search(r"\b(public\s+class\s+\w+|System\.out\.println|public\s+static\s+void\s+main)", code):
        return "Java"
    if re.search(r"\b(#include\s*<|std::cout|std::vector|int\s+main\s*\()", code):
        return "C++"
    if re.search(r"\b(package\s+main|func\s+main\(\)|fmt\.Println)", code):
        return "Go"
    if re.search(r"\b(fn\s+main\(\)|let\s+mut\s+|println!\()", code):
        return "Rust"
    if re.search(r"\b(<\?php|\$\w+\s*=)", code):
        return "PHP"
    if re.search(r"\b(SELECT\s+.*\s+FROM|CREATE\s+TABLE|INSERT\s+INTO)", code, re.IGNORECASE):
        return "SQL"
    if re.search(r"(<!DOCTYPE\s+html|<html|<div|<style)", code, re.IGNORECASE):
        return "HTML / CSS"

    return "Python"


def get_language_meta(language_name: str) -> Dict[str, Any]:
    """Retrieves language configuration metadata."""
    return SUPPORTED_LANGUAGES.get(language_name, SUPPORTED_LANGUAGES["Python"])
