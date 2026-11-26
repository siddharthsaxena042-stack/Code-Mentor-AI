"""
Tests for core/quality_scorer.py.
"""

from core.ast_analyzer import analyze_python_ast
from core.complexity_analyzer import analyze_complexity
from core.regex_rules import scan_code_patterns
from core.quality_scorer import calculate_quality_score
from utils.sample_snippets import SAMPLE_SNIPPETS


def test_clean_code_high_score():
    clean_sample = SAMPLE_SNIPPETS["Python: Clean & Production-Ready (A+ Grade Demo)"]["code"]
    ast_res = analyze_python_ast(clean_sample)
    comp_res = analyze_complexity(clean_sample, "Python")
    pat_res = scan_code_patterns(clean_sample, "Python")

    score_res = calculate_quality_score(ast_res, comp_res, pat_res, "Python")

    assert score_res.overall_score >= 85.0
    assert score_res.letter_grade in ("A+", "A")
    assert score_res.pillars.security >= 90.0
    assert score_res.pillars.maintainability >= 80.0


def test_buggy_code_low_score():
    buggy_sample = SAMPLE_SNIPPETS["Python: Buggy & Insecure (High Risk Demo)"]["code"]
    ast_res = analyze_python_ast(buggy_sample)
    comp_res = analyze_complexity(buggy_sample, "Python")
    pat_res = scan_code_patterns(buggy_sample, "Python")

    score_res = calculate_quality_score(ast_res, comp_res, pat_res, "Python")

    assert score_res.overall_score < 70.0
    assert score_res.letter_grade in ("C", "D", "F")
    assert len(score_res.deductions) > 0
    assert len(score_res.key_recommendations) > 0


def test_score_bounds_and_structure():
    code = "x = 10\nprint(x)"
    ast_res = analyze_python_ast(code)
    comp_res = analyze_complexity(code, "Python")
    pat_res = scan_code_patterns(code, "Python")

    score_res = calculate_quality_score(ast_res, comp_res, pat_res, "Python")

    assert 0.0 <= score_res.overall_score <= 100.0
    assert 0.0 <= score_res.pillars.security <= 100.0
    assert 0.0 <= score_res.pillars.maintainability <= 100.0
    assert 0.0 <= score_res.pillars.complexity <= 100.0
    assert 0.0 <= score_res.pillars.reliability <= 100.0
    assert 0.0 <= score_res.pillars.readability <= 100.0
