"""
Comprehensive Code Quality Scoring Algorithm.
Aggregates AST metrics, Cyclomatic Complexity, Maintainability Index, and Regex scan results
into a normalized 0-100 score, letter grade (A+ to F), and 5-pillar radar metrics.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from config import GRADE_THRESHOLDS
from core.ast_analyzer import ASTAnalysisResult
from core.complexity_analyzer import ComplexityResult
from core.regex_rules import PatternFinding


@dataclass
class PillarScores:
    security: float        # 0 - 100
    maintainability: float # 0 - 100
    complexity: float      # 0 - 100
    reliability: float     # 0 - 100
    readability: float     # 0 - 100


@dataclass
class QualityScoreResult:
    overall_score: float
    letter_grade: str
    grade_color: str
    grade_description: str
    pillars: PillarScores
    deductions: List[Dict[str, Any]] = field(default_factory=list)
    strengths: List[str] = field(default_factory=list)
    key_recommendations: List[str] = field(default_factory=list)


def calculate_quality_score(
    ast_result: Optional[ASTAnalysisResult],
    complexity_result: ComplexityResult,
    pattern_findings: List[PatternFinding],
    language: str = "Python",
) -> QualityScoreResult:
    """
    Computes a deterministic, transparent 0-100 Code Quality Score with category breakdowns.
    """
    deductions = []
    strengths = []
    recommendations = []

    # Initialize Pillar Base Scores (out of 100)
    sec_score = 100.0
    maint_score = float(complexity_result.maintainability_index)
    comp_score = 100.0
    rel_score = 100.0
    read_score = 100.0

    # 1. Syntax Check Penalty (Reliability Pillar)
    if ast_result and not ast_result.is_valid_syntax:
        rel_score -= 50.0
        deductions.append({
            "pillar": "Reliability",
            "penalty": 30,
            "reason": f"Syntax Error: {ast_result.syntax_error}",
        })
        recommendations.append("Fix syntax errors before running or analyzing code.")

    # 2. Complexity Penalty (Complexity Pillar)
    avg_cc = complexity_result.average_complexity
    max_cc = complexity_result.max_complexity

    if avg_cc > 15:
        penalty = min(40, (avg_cc - 15) * 2 + 20)
        comp_score -= penalty
        deductions.append({
            "pillar": "Complexity",
            "penalty": round(penalty, 1),
            "reason": f"High Average Cyclomatic Complexity ({avg_cc} > 15).",
        })
        recommendations.append("Decompose complex conditional trees and deeply nested loops into smaller functions.")
    elif avg_cc > 6:
        penalty = min(20, (avg_cc - 6) * 2)
        comp_score -= penalty
        deductions.append({
            "pillar": "Complexity",
            "penalty": round(penalty, 1),
            "reason": f"Moderate Cyclomatic Complexity ({avg_cc} > 6).",
        })
    else:
        strengths.append(f"Low cyclomatic complexity (avg: {avg_cc}). Code logic is straightforward.")

    if max_cc > 20:
        comp_score -= 15
        deductions.append({
            "pillar": "Complexity",
            "penalty": 15,
            "reason": f"Peak Cyclomatic Complexity is very high ({max_cc} in a single block).",
        })

    # 3. Maintainability Penalty (Maintainability Pillar)
    if maint_score < 50:
        deductions.append({
            "pillar": "Maintainability",
            "penalty": 20,
            "reason": f"Low Maintainability Index ({maint_score}/100).",
        })
        recommendations.append("Refactor large functions and increase code modularity to improve maintainability.")
    elif maint_score >= 80:
        strengths.append(f"High Maintainability Index ({maint_score}/100). Code is clean and modular.")

    # 4. Pattern & Security Findings Penalties
    for finding in pattern_findings:
        sev = finding.severity.upper()
        cat = finding.category

        if sev == "CRITICAL":
            sec_score -= 30
            rel_score -= 15
            deductions.append({
                "pillar": "Security",
                "penalty": 25,
                "reason": f"[CRITICAL] {finding.message} (Line {finding.line})",
            })
            recommendations.append(f"Critical Fix: {finding.suggestion}")
        elif sev == "HIGH":
            sec_score -= 20
            rel_score -= 10
            deductions.append({
                "pillar": "Security",
                "penalty": 15,
                "reason": f"[HIGH] {finding.message} (Line {finding.line})",
            })
            recommendations.append(finding.suggestion)
        elif sev == "MEDIUM":
            sec_score -= 10
            read_score -= 5
            deductions.append({
                "pillar": "Security",
                "penalty": 8,
                "reason": f"[MEDIUM] {finding.message} (Line {finding.line})",
            })
        elif sev == "LOW":
            read_score -= 3
            maint_score -= 2
            deductions.append({
                "pillar": "Readability",
                "penalty": 3,
                "reason": f"[LOW] {finding.message} (Line {finding.line})",
            })
        elif sev == "INFO":
            read_score -= 1

    # 5. AST Specific Penalties (Python only)
    if ast_result and ast_result.is_valid_syntax:
        for issue in ast_result.issues:
            if issue.category == "Security":
                sec_score -= 15
                deductions.append({
                    "pillar": "Security",
                    "penalty": 10,
                    "reason": f"AST Security Warning: {issue.message} (Line {issue.line})",
                })
            elif issue.category == "Anti-Pattern":
                maint_score -= 5
                rel_score -= 5
                deductions.append({
                    "pillar": "Maintainability",
                    "penalty": 5,
                    "reason": f"Anti-Pattern: {issue.message} (Line {issue.line})",
                })
            elif issue.category == "Design":
                read_score -= 3

        # Docstring documentation ratio
        metrics = ast_result.metrics
        tot_funcs = metrics.get("total_functions", 0)
        doc_funcs = metrics.get("documented_functions", 0)
        if tot_funcs > 0:
            doc_ratio = doc_funcs / tot_funcs
            if doc_ratio == 1.0:
                strengths.append("100% of functions include docstrings.")
            elif doc_ratio < 0.5:
                read_score -= 10
                deductions.append({
                    "pillar": "Readability",
                    "penalty": 8,
                    "reason": f"Poor documentation coverage ({doc_funcs}/{tot_funcs} functions documented).",
                })
                recommendations.append("Add docstrings and type annotations to all public functions.")

    # 6. Comment Density check
    if complexity_result.raw_metrics:
        c_ratio = complexity_result.raw_metrics.comment_ratio
        if c_ratio >= 15:
            strengths.append(f"Good comment density ({c_ratio}% of total lines).")
        elif c_ratio < 5 and complexity_result.raw_metrics.loc > 25:
            read_score -= 5
            recommendations.append("Add meaningful inline comments explaining complex business logic.")

    # Clamp Pillars between 0 and 100
    sec_score = round(max(0.0, min(100.0, sec_score)), 1)
    maint_score = round(max(0.0, min(100.0, maint_score)), 1)
    comp_score = round(max(0.0, min(100.0, comp_score)), 1)
    rel_score = round(max(0.0, min(100.0, rel_score)), 1)
    read_score = round(max(0.0, min(100.0, read_score)), 1)

    pillars = PillarScores(
        security=sec_score,
        maintainability=maint_score,
        complexity=comp_score,
        reliability=rel_score,
        readability=read_score,
    )

    # Weighted Overall Score Calculation
    # Security: 25%, Maintainability: 20%, Complexity: 20%, Reliability: 20%, Readability: 15%
    overall = (
        (sec_score * 0.25)
        + (maint_score * 0.20)
        + (comp_score * 0.20)
        + (rel_score * 0.20)
        + (read_score * 0.15)
    )
    overall = round(max(0.0, min(100.0, overall)), 1)

    # Determine Letter Grade
    letter_grade = "F"
    grade_color = "#991B1B"
    grade_description = "Critical Quality"

    for threshold, grade, color, desc in GRADE_THRESHOLDS:
        if overall >= threshold:
            letter_grade = grade
            grade_color = color
            grade_description = desc
            break

    if not strengths and overall > 75:
        strengths.append("Code adheres well to standard architectural patterns.")

    # Deduplicate recommendations
    unique_recs = []
    for r in recommendations:
        if r not in unique_recs:
            unique_recs.append(r)

    return QualityScoreResult(
        overall_score=overall,
        letter_grade=letter_grade,
        grade_color=grade_color,
        grade_description=grade_description,
        pillars=pillars,
        deductions=deductions,
        strengths=strengths,
        key_recommendations=unique_recs,
    )
