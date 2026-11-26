"""
Tests for core/complexity_analyzer.py.
"""

from core.complexity_analyzer import analyze_complexity, estimate_asymptotic_complexity


def test_python_complexity_analysis():
    code = """
def simple_addition(a, b):
    return a + b

def complex_function(x):
    if x > 10:
        if x > 20:
            return 1
        elif x > 15:
            return 2
        else:
            return 3
    else:
        return 0
"""
    res = analyze_complexity(code, "Python")
    assert res.language == "Python"
    assert res.maintainability_index > 0
    assert len(res.functions_complexity) >= 2
    # complex_function should have higher CC than simple_addition
    simple_f = next(f for f in res.functions_complexity if f.name == "simple_addition")
    comp_f = next(f for f in res.functions_complexity if f.name == "complex_function")
    assert simple_f.complexity == 1
    assert comp_f.complexity > simple_f.complexity


def test_generic_language_complexity_javascript():
    js_code = """
function calculateDiscount(user, amount) {
    if (user.isVip && amount > 100) {
        return amount * 0.8;
    } else if (user.isMember || amount > 50) {
        return amount * 0.9;
    } else {
        return amount;
    }
}
"""
    res = analyze_complexity(js_code, "JavaScript")
    assert res.language == "JavaScript"
    assert res.maintainability_index > 0
    assert len(res.functions_complexity) == 1
    assert res.functions_complexity[0].complexity >= 4


def test_empty_code_complexity():
    res = analyze_complexity("", "Python")
    assert res.average_complexity == 1.0
    assert res.maintainability_index == 100.0


def test_asymptotic_complexity_python_recursion_and_loop():
    recursive = """def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)
"""
    iterative = """def fibonacci(n):
    previous, current = 0, 1
    for _ in range(n):
        previous, current = current, previous + current
    return current
"""
    assert estimate_asymptotic_complexity(recursive, "Python") == ("O(2^n)", "O(n)")
    assert estimate_asymptotic_complexity(iterative, "Python") == ("O(n)", "O(1)")
