"""
Automated Test Runner for CodeMentor AI using Python's standard unittest framework.
Can be executed with: python run_tests.py
"""

import unittest
import sys
import os

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.ast_analyzer import analyze_python_ast
from core.complexity_analyzer import analyze_complexity
from core.regex_rules import scan_code_patterns
from core.quality_scorer import calculate_quality_score
from core.gemini_reviewer import review_code_with_gemini
from core.report_generator import generate_markdown_report, generate_json_report, generate_pdf_report
from utils.sample_snippets import SAMPLE_SNIPPETS
from utils.language_detector import detect_language_from_code


class TestCodeMentorAI(unittest.TestCase):

    def test_01_valid_ast_analysis(self):
        code = '''
def calculate_factorial(n: int) -> int:
    """Calculates the factorial of n."""
    if n <= 1:
        return 1
    return n * calculate_factorial(n - 1)
'''
        res = analyze_python_ast(code)
        self.assertTrue(res.is_valid_syntax)
        self.assertEqual(len(res.functions), 1)
        self.assertEqual(res.functions[0].name, "calculate_factorial")
        self.assertTrue(res.functions[0].has_docstring)
        self.assertTrue(res.functions[0].is_recursive)

    def test_02_syntax_error_detection(self):
        broken = "def broken(\n  x = 10\n  return x"
        res = analyze_python_ast(broken)
        self.assertFalse(res.is_valid_syntax)
        self.assertIsNotNone(res.syntax_error)
        self.assertGreaterEqual(len(res.issues), 1)

    def test_03_dangerous_calls_detection(self):
        code = '''
import os
def run_cmd(payload):
    eval(payload)
    exec("import sys")
    os.system("rm -rf /")
'''
        res = analyze_python_ast(code)
        security_issues = [i for i in res.issues if i.category == "Security"]
        self.assertGreaterEqual(len(security_issues), 3)

    def test_04_complexity_analysis_python(self):
        code = SAMPLE_SNIPPETS["Python: Buggy & Insecure (High Risk Demo)"]["code"]
        res = analyze_complexity(code, "Python")
        self.assertGreater(res.average_complexity, 1.0)
        self.assertIsNotNone(res.maintainability_index)

    def test_05_complexity_analysis_javascript(self):
        js = SAMPLE_SNIPPETS["JavaScript: Insecure & Leaky DOM (Web Demo)"]["code"]
        res = analyze_complexity(js, "JavaScript")
        self.assertEqual(res.language, "JavaScript")
        self.assertGreater(res.maintainability_index, 0)

    def test_06_regex_pattern_secret_detection(self):
        code = 'API_KEY = "sk-demo-exposed-secret-key-981273918237912837192837"\n'
        findings = scan_code_patterns(code, "Python")
        self.assertGreaterEqual(len(findings), 1)
        self.assertEqual(findings[0].category, "Secret Leak")

    def test_07_quality_score_calculation(self):
        clean = SAMPLE_SNIPPETS["Python: Clean & Production-Ready (A+ Grade Demo)"]["code"]
        ast_res = analyze_python_ast(clean)
        comp_res = analyze_complexity(clean, "Python")
        pat_res = scan_code_patterns(clean, "Python")
        score_res = calculate_quality_score(ast_res, comp_res, pat_res, "Python")

        self.assertGreaterEqual(score_res.overall_score, 80.0)
        self.assertIn(score_res.letter_grade, ["A+", "A"])
        self.assertGreaterEqual(score_res.pillars.security, 90.0)

    def test_08_gemini_mock_review(self):
        code = "def add(a, b):\n    return a + b"
        ai_res = review_code_with_gemini(code, "Python", force_mock=True)
        self.assertTrue(ai_res.is_success)
        self.assertTrue(ai_res.is_mock)
        self.assertGreater(len(ai_res.summary), 20)
        self.assertGreater(len(ai_res.refactored_code), 0)

    def test_09_report_generation(self):
        code = "def sample(): pass"
        ast_res = analyze_python_ast(code)
        comp_res = analyze_complexity(code, "Python")
        pat_res = scan_code_patterns(code, "Python")
        score_res = calculate_quality_score(ast_res, comp_res, pat_res, "Python")
        ai_res = review_code_with_gemini(code, "Python", force_mock=True)

        md = generate_markdown_report(code, "Python", score_res, comp_res, ast_res, pat_res, ai_res)
        self.assertIn("CodeMentor AI", md)

        js = generate_json_report(code, "Python", score_res, comp_res, ast_res, pat_res, ai_res)
        self.assertIn("overall_score", js)

        pdf = generate_pdf_report(code, "Python", score_res, comp_res, ast_res, pat_res, ai_res)
        self.assertGreater(len(pdf), 50)

    def test_10_language_detection(self):
        py_code = "def func():\n    print('Hello')"
        js_code = "function test() {\n    console.log('Hello');\n}"
        self.assertEqual(detect_language_from_code(py_code), "Python")
        self.assertEqual(detect_language_from_code(js_code), "JavaScript")


if __name__ == "__main__":
    unittest.main(verbosity=2)
