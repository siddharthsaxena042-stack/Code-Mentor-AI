"""
Tests for core/ast_analyzer.py.
"""

from core.ast_analyzer import analyze_python_ast


def test_valid_python_syntax():
    code = """
def calculate_sum(a: int, b: int) -> int:
    \"\"\"Calculates sum of two integers.\"\"\"
    return a + b
"""
    result = analyze_python_ast(code)
    assert result.is_valid_syntax is True
    assert result.syntax_error is None
    assert len(result.functions) == 1
    assert result.functions[0].name == "calculate_sum"
    assert result.functions[0].has_docstring is True


def test_invalid_python_syntax():
    broken_code = """
def bad_func(
    x = 10
    return x
"""
    result = analyze_python_ast(broken_code)
    assert result.is_valid_syntax is False
    assert result.syntax_error is not None
    assert result.syntax_error_line is not None
    assert len(result.issues) > 0


def test_dangerous_eval_exec_detection():
    code = """
def execute_payload(payload):
    eval(payload)
    exec("import os")
"""
    result = analyze_python_ast(code)
    assert result.is_valid_syntax is True
    security_issues = [i for i in result.issues if i.category == "Security"]
    assert len(security_issues) >= 2


def test_wildcard_import_and_bare_except():
    code = """
from math import *

def divide_numbers(a, b):
    try:
        return a / b
    except:
        pass
"""
    result = analyze_python_ast(code)
    assert result.is_valid_syntax is True
    wildcard_issues = [i for i in result.issues if "Wildcard import" in i.message]
    bare_except_issues = [i for i in result.issues if "Bare 'except:'" in i.message]
    assert len(wildcard_issues) == 1
    assert len(bare_except_issues) == 1
