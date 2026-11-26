"""
Tests for core/gemini_reviewer.py.
"""

from core.gemini_reviewer import review_code_with_gemini


def test_mock_review_generation():
    code = "def add(a, b):\n    return a + b"
    result = review_code_with_gemini(
        source_code=code,
        language="Python",
        force_mock=True,
    )
    assert result.is_success is True
    assert result.is_mock is True
    assert len(result.summary) > 20
    assert len(result.performance_tips) > 0
    assert len(result.best_practices) > 0
    assert len(result.refactored_code) > 0


def test_mock_review_actually_improves_python_code():
    code = '''def fibonacci_priority_weight(n):
    if n <= 1:
        return n
    return fibonacci_priority_weight(n - 1) + fibonacci_priority_weight(n - 2)

API_KEY = "sk-demo-secret-value"
value = eval("1 + 1")
'''
    result = review_code_with_gemini(
        source_code=code,
        language="Python",
        force_mock=True,
    )
    assert "ast.literal_eval" in result.refactored_code
    assert "O(n)" in result.refactored_code
    assert "os.getenv" in result.refactored_code
    assert result.refactored_code != code


def test_empty_code_gemini_review():
    result = review_code_with_gemini(
        source_code="",
        language="Python",
    )
    assert result.is_success is False
    assert result.error_message == "No code entered."
