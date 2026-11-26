"""
Complexity and Maintainability Analyzer using Radon and Multi-Language Heuristics.
Evaluates Cyclomatic Complexity (CC), Maintainability Index (MI), Raw Metrics, and Halstead Metrics.
Includes a universal AST-based Python complexity engine that runs seamlessly across all Python 3.x versions.
"""

import re
import ast
import math
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

try:
    import radon.complexity as radon_cc
    import radon.metrics as radon_metrics
    import radon.raw as radon_raw
    RADON_AVAILABLE = True
except ImportError:
    RADON_AVAILABLE = False


@dataclass
class FunctionComplexity:
    name: str
    complexity: int
    rank: str  # A, B, C, D, E, F
    lineno: int
    col_offset: int
    is_method: bool = False
    classname: Optional[str] = None


@dataclass
class RawMetrics:
    loc: int  # Lines of Code
    lloc: int  # Logical Lines of Code
    sloc: int  # Source Lines of Code
    comments: int
    multi_comments: int
    blank_lines: int
    comment_ratio: float  # Percentage of comments


@dataclass
class HalsteadMetrics:
    h1: int = 0  # Distinct operators
    h2: int = 0  # Distinct operands
    N1: int = 0  # Total operators
    N2: int = 0  # Total operands
    vocabulary: int = 0
    length: int = 0
    calculated_length: float = 0.0
    volume: float = 0.0
    difficulty: float = 0.0
    effort: float = 0.0
    time: float = 0.0
    bugs: float = 0.0


@dataclass
class ComplexityResult:
    language: str
    average_complexity: float
    max_complexity: int
    maintainability_index: float
    maintainability_rank: str  # A, B, C
    time_complexity: str = "O(1)"
    space_complexity: str = "O(1)"
    functions_complexity: List[FunctionComplexity] = field(default_factory=list)
    raw_metrics: Optional[RawMetrics] = None
    halstead_metrics: Optional[HalsteadMetrics] = None
    risk_summary: Dict[str, int] = field(default_factory=dict)


def _get_cc_rank(cc: int) -> str:
    if cc <= 5:
        return "A"
    elif cc <= 10:
        return "B"
    elif cc <= 20:
        return "C"
    elif cc <= 30:
        return "D"
    elif cc <= 40:
        return "E"
    return "F"


def _get_mi_rank(mi: float) -> str:
    if mi >= 80:
        return "A"
    elif mi >= 65:
        return "B"
    return "C"


def _compute_python_ast_complexity(source_code: str) -> List[FunctionComplexity]:
    """
    Direct AST-based Cyclomatic Complexity calculation for Python functions & methods.
    Robust across all Python versions (3.8 - 3.13+).
    """
    functions_comp: List[FunctionComplexity] = []
    try:
        tree = ast.parse(source_code)
    except Exception:
        return functions_comp

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Base CC = 1
            cc = 1
            for child in ast.walk(node):
                if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor, ast.ExceptHandler, ast.With, ast.Assert, ast.IfExp)):
                    cc += 1
                elif isinstance(child, ast.BoolOp):
                    # And / Or add decision points
                    cc += len(child.values) - 1

            rank = _get_cc_rank(cc)
            functions_comp.append(
                FunctionComplexity(
                    name=node.name,
                    complexity=cc,
                    rank=rank,
                    lineno=node.lineno,
                    col_offset=node.col_offset,
                    is_method=False,
                )
            )

    return sorted(functions_comp, key=lambda f: f.lineno)


def _analyze_python_radon(source_code: str) -> ComplexityResult:
    """Analyze Python code using AST and Radon metrics."""
    functions_comp: List[FunctionComplexity] = []
    avg_cc = 1.0
    max_cc = 1
    mi_score = 100.0
    mi_rank = "A"
    raw_res = None
    halstead_res = None

    # 1. Cyclomatic Complexity via Radon or fallback to AST
    try:
        blocks = radon_cc.cc_visit(source_code)
        if blocks:
            total_cc = 0
            for block in blocks:
                if isinstance(block, radon_cc.Class):
                    for method in block.methods:
                        f_comp = FunctionComplexity(
                            name=f"{block.name}.{method.name}",
                            complexity=method.complexity,
                            rank=method.letter_rank,
                            lineno=method.lineno,
                            col_offset=method.col_offset,
                            is_method=True,
                            classname=block.name,
                        )
                        functions_comp.append(f_comp)
                        total_cc += method.complexity
                        max_cc = max(max_cc, method.complexity)
                else:
                    f_comp = FunctionComplexity(
                        name=block.name,
                        complexity=block.complexity,
                        rank=block.letter_rank,
                        lineno=block.lineno,
                        col_offset=block.col_offset,
                        is_method=False,
                    )
                    functions_comp.append(f_comp)
                    total_cc += block.complexity
                    max_cc = max(max_cc, block.complexity)
    except Exception:
        pass

    # If radon returned 0 functions (e.g. Python 3.13 compatibility), use AST calculator
    if not functions_comp:
        functions_comp = _compute_python_ast_complexity(source_code)
        if functions_comp:
            max_cc = max(f.complexity for f in functions_comp)

    if functions_comp:
        avg_cc = round(sum(f.complexity for f in functions_comp) / len(functions_comp), 2)

    # 2. Maintainability Index
    try:
        mi_score = round(radon_metrics.mi_visit(source_code, multi=True), 2)
        mi_rank = _get_mi_rank(mi_score)
    except Exception:
        mi_score = 75.0
        mi_rank = "B"

    # 3. Raw Metrics
    try:
        raw = radon_raw.analyze(source_code)
        c_ratio = round((raw.comments / raw.loc * 100) if raw.loc > 0 else 0.0, 2)
        raw_res = RawMetrics(
            loc=raw.loc,
            lloc=raw.lloc,
            sloc=raw.sloc,
            comments=raw.comments,
            multi_comments=raw.multi,
            blank_lines=raw.blank,
            comment_ratio=c_ratio,
        )
    except Exception:
        lines = source_code.splitlines()
        loc = len(lines)
        blanks = sum(1 for l in lines if not l.strip())
        raw_res = RawMetrics(
            loc=loc,
            lloc=loc - blanks,
            sloc=loc - blanks,
            comments=0,
            multi_comments=0,
            blank_lines=blanks,
            comment_ratio=0.0,
        )

    # 4. Halstead Metrics
    try:
        h = radon_metrics.h_visit(source_code)
        if h and h.total:
            total_h = h.total
            halstead_res = HalsteadMetrics(
                h1=total_h.h1,
                h2=total_h.h2,
                N1=total_h.N1,
                N2=total_h.N2,
                vocabulary=total_h.vocabulary,
                length=total_h.length,
                calculated_length=round(total_h.calculated_length, 2),
                volume=round(total_h.volume, 2),
                difficulty=round(total_h.difficulty, 2),
                effort=round(total_h.effort, 2),
                time=round(total_h.time, 2),
                bugs=round(total_h.bugs, 3),
            )
    except Exception:
        pass

    # Risk Summary Count
    risk_summary = {
        "Low Risk (A/B)": sum(1 for f in functions_comp if f.rank in ("A", "B")),
        "Moderate Risk (C)": sum(1 for f in functions_comp if f.rank == "C"),
        "High Risk (D/E/F)": sum(1 for f in functions_comp if f.rank in ("D", "E", "F")),
    }

    return ComplexityResult(
        language="Python",
        average_complexity=avg_cc,
        max_complexity=max_cc,
        maintainability_index=mi_score,
        maintainability_rank=mi_rank,
        functions_complexity=functions_comp,
        raw_metrics=raw_res,
        halstead_metrics=halstead_res,
        risk_summary=risk_summary,
    )


def _analyze_generic_complexity(source_code: str, language: str) -> ComplexityResult:
    """
    Algorithmic complexity & maintainability estimator for non-Python languages
    (JavaScript, TypeScript, Java, C++, C, Go, Rust, PHP, etc.).
    """
    lines = source_code.splitlines()
    loc = len(lines)
    blank_lines = sum(1 for l in lines if not l.strip())

    comment_lines = 0
    in_block_comment = False
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if "/*" in stripped:
            in_block_comment = True
            comment_lines += 1
            if "*/" in stripped:
                in_block_comment = False
            continue
        if in_block_comment:
            comment_lines += 1
            if "*/" in stripped:
                in_block_comment = False
            continue
        if stripped.startswith("//") or stripped.startswith("#") or stripped.startswith("--"):
            comment_lines += 1

    sloc = max(1, loc - blank_lines - comment_lines)
    comment_ratio = round((comment_lines / loc * 100) if loc > 0 else 0.0, 2)

    raw_res = RawMetrics(
        loc=loc,
        lloc=sloc,
        sloc=sloc,
        comments=comment_lines,
        multi_comments=0,
        blank_lines=blank_lines,
        comment_ratio=comment_ratio,
    )

    # Generic Function detection regexes (excluding reserved control keywords)
    RESERVED_CONTROL = {"if", "else", "for", "while", "switch", "catch", "try", "return", "case", "default"}
    func_pattern = re.compile(
        r"(?:function\s+([a-zA-Z0-9_$]+)|(?:public|private|protected|static|\s)+\s+[a-zA-Z0-9_\<\>\[\]]+\s+([a-zA-Z0-9_$]+)\s*\([^)]*\)\s*\{|([a-zA-Z0-9_$]+)\s*=\s*(?:async\s*)?\([^)]*\)\s*=>|func\s+([a-zA-Z0-9_$]+)|fn\s+([a-zA-Z0-9_$]+))"
    )

    # Decision points patterns
    branch_keywords = [
        r"\bif\b", r"\belse\s+if\b", r"\belif\b", r"\bfor\b", r"\bwhile\b",
        r"\bcase\b", r"\bcatch\b", r"\bexcept\b", r"&&", r"\|\|", r"\?\s*[^:]+:"
    ]
    branch_regex = re.compile("|".join(branch_keywords))

    functions_comp: List[FunctionComplexity] = []
    current_func: Optional[str] = None
    func_line = 1
    func_cc = 1

    for idx, line in enumerate(lines, start=1):
        match = func_pattern.search(line)
        if match:
            matched_name = next((g for g in match.groups() if g is not None), None)
            if matched_name and matched_name.lower() not in RESERVED_CONTROL:
                if current_func:
                    rank = _get_cc_rank(func_cc)
                    functions_comp.append(FunctionComplexity(
                        name=current_func,
                        complexity=func_cc,
                        rank=rank,
                        lineno=func_line,
                        col_offset=0,
                    ))
                current_func = matched_name
                func_line = idx
                func_cc = 1

        branches = len(branch_regex.findall(line))
        func_cc += branches

    if current_func:
        rank = _get_cc_rank(func_cc)
        functions_comp.append(FunctionComplexity(
            name=current_func,
            complexity=func_cc,
            rank=rank,
            lineno=func_line,
            col_offset=0,
        ))

    total_branches = len(branch_regex.findall(source_code))
    overall_cc = max(1, total_branches + 1)
    avg_cc = round(
        (sum(f.complexity for f in functions_comp) / len(functions_comp))
        if functions_comp
        else float(overall_cc),
        2,
    )
    max_cc = max([f.complexity for f in functions_comp] + [overall_cc])

    words = re.findall(r"\b\w+\b", source_code)
    unique_words = len(set(words))
    total_words = len(words)
    estimated_volume = total_words * math.log2(max(2, unique_words)) if total_words > 0 else 10.0

    try:
        raw_mi = (
            171
            - (5.2 * math.log(max(1.0, estimated_volume)))
            - (0.23 * overall_cc)
            - (16.2 * math.log(max(1.0, float(loc))))
        )
        comment_boost = min(15.0, comment_ratio * 0.5)
        calculated_mi = min(100.0, max(0.0, ((raw_mi + comment_boost) * 100.0 / 171.0)))
        mi_score = round(calculated_mi, 2)
    except Exception:
        mi_score = 70.0

    mi_rank = _get_mi_rank(mi_score)

    risk_summary = {
        "Low Risk (A/B)": sum(1 for f in functions_comp if f.rank in ("A", "B")),
        "Moderate Risk (C)": sum(1 for f in functions_comp if f.rank == "C"),
        "High Risk (D/E/F)": sum(1 for f in functions_comp if f.rank in ("D", "E", "F")),
    }

    halstead_res = HalsteadMetrics(
        vocabulary=unique_words,
        length=total_words,
        volume=round(estimated_volume, 2),
        difficulty=round((unique_words / 2.0) if unique_words else 1.0, 2),
        effort=round(estimated_volume * (unique_words / 2.0), 2),
        bugs=round(estimated_volume / 3000.0, 3),
    )

    return ComplexityResult(
        language=language,
        average_complexity=avg_cc,
        max_complexity=max_cc,
        maintainability_index=mi_score,
        maintainability_rank=mi_rank,
        functions_complexity=functions_comp,
        raw_metrics=raw_res,
        halstead_metrics=halstead_res,
        risk_summary=risk_summary,
    )


def analyze_complexity(source_code: str, language: str = "Python") -> ComplexityResult:
    """Universal complexity entry point."""
    if not source_code or not source_code.strip():
        return ComplexityResult(
            language=language,
            average_complexity=1.0,
            max_complexity=1,
            maintainability_index=100.0,
            maintainability_rank="A",
            raw_metrics=RawMetrics(0, 0, 0, 0, 0, 0, 0.0),
        )

    if language.lower() == "python":
        result = _analyze_python_radon(source_code)
    else:
        result = _analyze_generic_complexity(source_code, language)

    result.time_complexity, result.space_complexity = estimate_asymptotic_complexity(source_code, language)
    return result


def estimate_asymptotic_complexity(source_code: str, language: str = "Python") -> tuple[str, str]:
    """Estimate practical time and auxiliary-space complexity using conservative heuristics."""
    text = source_code or ""

    if language.lower() == "python":
        try:
            tree = ast.parse(text)
        except Exception:
            tree = None
        if tree is not None:
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    calls = [
                        child.func.id
                        for child in ast.walk(node)
                        if isinstance(child, ast.Call)
                        and isinstance(child.func, ast.Name)
                    ]
                    recursive_calls = sum(1 for name in calls if name == node.name)
                    if recursive_calls >= 2:
                        time = "O(2^n)"
                        space = "O(n)"
                    elif recursive_calls == 1:
                        time = "O(n)" if re.search(r"\bn\s*[-+*/]\s*1\b", ast.unparse(node)) else "O(log n)"
                        space = "O(n)"
                    else:
                        loop_depth = 0
                        max_loop_depth = 0
                        for child in ast.walk(node):
                            if isinstance(child, (ast.For, ast.AsyncFor, ast.While)):
                                nested_depth = 1
                                for parent in ast.walk(node):
                                    if isinstance(parent, (ast.For, ast.AsyncFor, ast.While)):
                                        for desc in ast.walk(parent):
                                            if desc is child:
                                                nested_depth += 1
                                                break
                                max_loop_depth = max(max_loop_depth, nested_depth)
                        loops = [child for child in ast.walk(node) if isinstance(child, (ast.For, ast.AsyncFor, ast.While))]
                        nested_loops = 1 if len(loops) >= 2 else 0
                        time = "O(n log n)" if re.search(r"\.sort\(|sorted\(", ast.unparse(node)) else (
                            f"O(n^{len(loops)})" if nested_loops else ("O(n)" if loops else "O(1)")
                        )
                        allocated = any(
                            isinstance(child, (ast.List, ast.Dict, ast.Set))
                            or (
                                isinstance(child, ast.Call)
                                and isinstance(child.func, ast.Name)
                                and child.func.id in {"list", "dict", "set"}
                            )
                            for child in ast.walk(node)
                        )
                        space = "O(n)" if allocated or "cache" in node.name.lower() else "O(1)"
                    return time, space

    lower = text.lower()
    max_loop_depth = 0
    lines = text.splitlines()
    indent_depth = []
    loop_pattern = re.compile(r"\b(for|while)\b")
    sort_present = bool(re.search(r"\bsort\w*\b|order\s+by", lower))

    for line in lines:
        if loop_pattern.search(line):
            indent = len(line) - len(line.lstrip())
            indent_depth = [depth for depth in indent_depth if depth < indent]
            indent_depth.append(indent)
            max_loop_depth = max(max_loop_depth, len(indent_depth))

    if sort_present:
        time = "O(n log n)"
    elif max_loop_depth >= 2:
        time = f"O(n^{max_loop_depth})"
    elif max_loop_depth == 1:
        time = "O(n)"
    else:
        time = "O(1)"

    allocation = bool(re.search(r"(new\s+(list|array|set|map|vector|int\[\])|malloc|calloc|\[\]|append|push|add\s*\()", lower))
    recursion = bool(re.search(r"\b([a-zA-Z_$][\w$]*)\b[^;{]*\(\s*[^;]*\)", lower))
    space = "O(n)" if allocation or recursion else "O(1)"
    return time, space
