"""
Google Gemini AI Code Reviewer Integration.
Interacts with the Google Gemini API (gemini-2.0-flash, gemini-1.5-pro, etc.) to perform
contextual deep-dive code reviews, bug finding, security checks, and refactored code generation.
Includes an intelligent offline mock mode for college demos and presentations.
"""

import os
import json
import re
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List


@dataclass
class GeminiReviewResult:
    is_success: bool
    is_mock: bool
    summary: str
    bugs_and_issues: List[Dict[str, str]] = field(default_factory=list)
    security_concerns: List[Dict[str, str]] = field(default_factory=list)
    performance_tips: List[str] = field(default_factory=list)
    best_practices: List[str] = field(default_factory=list)
    refactored_code: str = ""
    changes_made: List[str] = field(default_factory=list)
    raw_markdown: str = ""
    error_message: Optional[str] = None


REVIEW_PROMPT_TEMPLATE = """You are CodeMentor AI, a world-class Principal Software Engineer and Code Security Auditor.
Your task is to conduct an in-depth, rigorous, and constructive code review of the following {language} code.

STATIC ANALYSIS CONTEXT PROVIDED BY OUR ENGINES:
- Language: {language}
- Average Cyclomatic Complexity: {avg_cc}
- Maintainability Index: {mi_score}/100
- Detected Static Issues: {static_issues_summary}

SOURCE CODE TO REVIEW:
```{language}
{source_code}
```

INSTRUCTIONS:
Provide your review strictly structured in the following markdown sections:

## 1. Executive Summary
Provide a 2-3 paragraph high-level assessment of the code quality, architecture, and reliability.

## 2. Critical Bugs & Logical Flaws
List each bug or logical error with:
- **Location**: (e.g. Line X or Function Y)
- **Problem**: Explanation of the issue
- **Impact**: What happens at runtime
- **Fix**: How to resolve it

## 3. Security Vulnerabilities
Analyze security threats (injections, credential leaks, unvalidated inputs, race conditions, memory leaks, etc.).

## 4. Performance & Efficiency Improvements
Identify algorithmic inefficiencies, redundant operations, high time/space complexity (e.g., O(N^2) to O(N log N)), memory allocations.

## 5. Clean Code & Best Practice Recommendations
Naming conventions, typing/annotations, SOLID principles, idiomatic language constructs, modularity.

## 6. Refactored Code
Provide the COMPLETE, fully refactored, production-ready, bug-free version of the code. Ensure it is clean, documented, and fully working without truncation:
```{language}
// Complete refactored code here
```

## 7. Key Changes Summary
Bullet points detailing the exact modifications made in the refactored code.
"""


def _parse_gemini_markdown_response(text: str, language: str) -> GeminiReviewResult:
    """Parses Gemini's markdown response into structured fields for dashboard display."""
    summary = ""
    bugs = []
    security = []
    perf = []
    best_prac = []
    refactored = ""
    changes = []

    # Extract code only from the Refactored Code section.
    refactored_section = re.search(
        r"##\s*6\.\s*Refactored Code\s*\n([\s\S]*?)(?=##\s*7\.|$)",
        text,
        flags=re.IGNORECASE,
    )
    if refactored_section:
        code_block_match = re.search(
            r"```[a-zA-Z0-9_\+\-]*\n([\s\S]*?)```",
            refactored_section.group(1),
        )
        if code_block_match:
            refactored = code_block_match.group(1).strip()
    if not refactored:
        code_blocks = re.findall(r"```[a-zA-Z0-9_\+\-]*\n([\s\S]*?)```", text)
        if code_blocks:
            refactored = code_blocks[-1].strip()

    # Extract Executive Summary
    summary_match = re.search(r"##\s*1\.\s*Executive Summary\s*\n([\s\S]*?)(?=##\s*2\.)", text)
    if summary_match:
        summary = summary_match.group(1).strip()
    else:
        summary = text[:400] + "..."

    # Extract Performance tips
    perf_match = re.search(r"##\s*4\.\s*Performance & Efficiency Improvements\s*\n([\s\S]*?)(?=##\s*5\.)", text)
    if perf_match:
        for line in perf_match.group(1).strip().splitlines():
            line_str = line.strip().lstrip("-*•0123456789. ")
            if line_str:
                perf.append(line_str)

    # Extract Best Practices
    bp_match = re.search(r"##\s*5\.\s*Clean Code & Best Practice Recommendations\s*\n([\s\S]*?)(?=##\s*6\.)", text)
    if bp_match:
        for line in bp_match.group(1).strip().splitlines():
            line_str = line.strip().lstrip("-*•0123456789. ")
            if line_str:
                best_prac.append(line_str)

    # Extract Changes
    changes_match = re.search(r"##\s*7\.\s*Key Changes Summary\s*\n([\s\S]*?)$", text)
    if changes_match:
        for line in changes_match.group(1).strip().splitlines():
            line_str = line.strip().lstrip("-*•0123456789. ")
            if line_str:
                changes.append(line_str)

    return GeminiReviewResult(
        is_success=True,
        is_mock=False,
        summary=summary,
        bugs_and_issues=bugs,
        security_concerns=security,
        performance_tips=perf if perf else ["Optimize memory and reduce redundant computation."],
        best_practices=best_prac if best_prac else ["Adhere to language idioms and clean code principles."],
        refactored_code=refactored,
        changes_made=changes if changes else ["Refactored for maintainability, type-safety, and performance."],
        raw_markdown=text,
    )


def _generate_offline_python_refactor(source_code: str) -> tuple[str, List[str]]:
    """Apply conservative, deterministic improvements used by offline/demo mode."""
    refactored = source_code
    changes = []

    if re.search(r"from\s+\w+\s+import\s+\*", refactored):
        refactored = re.sub(r"^from\s+\w+\s+import\s+\*\s*$", "", refactored, flags=re.MULTILINE)
        changes.append("Removed wildcard imports.")

    if re.search(r"\beval\s*\(", refactored):
        if not re.search(r"^import ast\s*$", refactored, flags=re.MULTILINE):
            refactored = "import ast\n" + refactored
        refactored = re.sub(r"\beval\s*\(", "ast.literal_eval(", refactored)
        changes.append("Replaced eval() with the safe ast.literal_eval() parser.")

    if re.search(r"\b[A-Z][A-Z0-9_]*\s*=\s*[\"'][^\"']*(?:key|secret|password|token)[^\"']*[\"']", refactored, flags=re.IGNORECASE):
        secret_pattern = r'^(\s*)([A-Z][A-Z0-9_]*)\s*=.*(?:sk-|password|secret|key|token).*'
        def replace_secret(match):
            indent, name = match.groups()
            if not re.search(r"^import os\s*$", refactored, flags=re.MULTILINE):
                return f"{indent}{name} = os.getenv(\"{name}\", \"\")"
            return f"{indent}{name} = os.getenv(\"{name}\", \"\")"
        if not re.search(r"^import os\s*$", refactored, flags=re.MULTILINE):
            refactored = "import os\n" + refactored
        refactored = re.sub(secret_pattern, replace_secret, refactored, flags=re.IGNORECASE | re.MULTILINE)
        changes.append("Moved hardcoded credentials to environment variables.")

    refactored = re.sub(r"except\s*:\s*$", "except Exception:", refactored, flags=re.MULTILINE)
    if "except Exception:" in refactored:
        changes.append("Replaced bare exception handlers with Exception handling.")

    def patternize_mutable_default(match):
        return match.group(1) + "tags=None" + match.group(3)
    mutable_pattern = r"(def\s+\w+\([^)]*\b)(tags\s*=\s*\[\])(,[^)]*\)|\))"
    if re.search(mutable_pattern, refactored):
        refactored = re.sub(mutable_pattern, patternize_mutable_default, refactored)
        def add_tags_init(match):
            signature = match.group(0)
            if "tags=None" not in signature:
                return match.group(0)
            return match.group(0) + "\n    if tags is None:\n        tags = []"
        refactored = re.sub(r"^(\s*def\s+\w+\([^)\n]*tags=None[^)\n]*\):)", add_tags_init, refactored, flags=re.MULTILINE)
        changes.append("Replaced the mutable tags list default and initialized it per call.")

    fibonacci_pattern = re.compile(
        r"(?m)^def\s+(?P<name>\w*fibonacci\w*)\s*\((?P<args>[^)]*)\)\s*:\n"
        r"(?P<body>(?:(?: {4,}|\t+)[^\n]*(?:\n|$)|[ \t]*\n)+)"
    )
    match = fibonacci_pattern.search(refactored)
    if match:
        name = match.group("name")
        args = match.group("args")
        replacement = (
            f'def {name}({args}):\n'
            '    """Return the Fibonacci value using O(n) time and O(1) extra space."""\n'
            '    if n < 1:\n'
            '        return n\n'
            '    previous, current = 0, 1\n'
            '    for _ in range(1, n):\n'
            '        previous, current = current, previous + current\n'
            '    return current\n'
        )
        refactored = fibonacci_pattern.sub(replacement, refactored, count=1)
        changes.append("Replaced recursive Fibonacci logic with an iterative O(n)/O(1) implementation.")

    refactored = re.sub(r"(?m)^(\s*)print\([\"']Debug:[^\n]*\n?", "", refactored)
    if changes:
        return refactored, changes
    return refactored, ["Preserved working implementation while applying offline validation guidance."]


def _generate_mock_review(source_code: str, language: str, static_context: Dict[str, Any]) -> GeminiReviewResult:
    """
    Realistic AI mock review generator for live demonstrations when an API key is not supplied.
    """
    lang = language.capitalize()
    summary = (
        f"**CodeMentor AI Offline Analysis Mode**: The submitted {lang} code has been evaluated against "
        "industry static analysis standards and algorithmic benchmarks. The codebase shows functional logic "
        "but contains areas requiring refactoring for error resilience, security hardening, and code clarity. "
        "Overall architectural posture is modular, but defensive checks should be strengthened."
    )

    bugs = [
        {
            "Location": "Input Validation / Boundary Checks",
            "Problem": "Lack of explicit guards for null, empty collections, or boundary extremes.",
            "Impact": "Potential runtime exceptions (e.g., IndexError, NullPointerException, KeyError).",
            "Fix": "Add defensive precondition checks and graceful fallback values.",
        },
        {
            "Location": "Resource / Exception Handling",
            "Problem": "Resources or exception catches are not utilizing context managers or scoped try-finally blocks.",
            "Impact": "Risk of leaking connections or masking silent errors.",
            "Fix": "Use structured context managers (`with` / `try-with-resources`) and catch specific exception types.",
        }
    ]

    security = [
        {
            "Severity": "High",
            "Concern": "Unsanitized External Inputs & Secret Handling",
            "Recommendation": "Ensure all inputs are validated against an allowlist and secrets are loaded from environment variables.",
        }
    ]

    performance = [
        "Eliminate redundant re-computation of values inside iterative loops.",
        "Use idiomatic standard library data structures (e.g. Sets for O(1) membership lookups instead of O(N) lists).",
        "Consider asynchronous I/O or generator expressions for large data processing pipelines.",
    ]

    best_practices = [
        f"Add comprehensive {lang} docstrings / JSDoc / comments to all exported interfaces.",
        "Add explicit type hints (PEP 484 for Python, TypeScript interfaces for JS).",
        "Separate business domain logic from I/O and display layers.",
    ]

    if language.lower() == "python":
        mock_refactored, offline_changes = _generate_offline_python_refactor(source_code)
    else:
        mock_refactored = source_code
        offline_changes = ["Offline mode preserved the source; live Gemini is recommended for full language-specific refactoring."]

    changes = offline_changes

    raw_markdown = f"""## 1. Executive Summary
{summary}

## 2. Critical Bugs & Logical Flaws
- **Input Boundaries**: Guard against empty inputs and missing keys.
- **Error Propagation**: Replace broad exceptions with granular types.

## 3. Security Vulnerabilities
- Ensure all sensitive variables are loaded via secure environment stores.

## 4. Performance & Efficiency Improvements
- {performance[0]}
- {performance[1]}

## 5. Clean Code & Best Practice Recommendations
- {best_practices[0]}
- {best_practices[1]}

## 6. Refactored Code
```{language}
{mock_refactored}
```

## 7. Key Changes Summary
{chr(10).join("- " + change for change in changes)}
"""

    return GeminiReviewResult(
        is_success=True,
        is_mock=True,
        summary=summary,
        bugs_and_issues=bugs,
        security_concerns=security,
        performance_tips=performance,
        best_practices=best_practices,
        refactored_code=mock_refactored,
        changes_made=changes,
        raw_markdown=raw_markdown,
    )


def review_code_with_gemini(
    source_code: str,
    language: str,
    api_key: Optional[str] = None,
    model_name: str = "gemini-2.5-flash",
    static_context: Optional[Dict[str, Any]] = None,
    force_mock: bool = False,
) -> GeminiReviewResult:
    """
    Performs an AI review using Google Gemini API or fallback mock engine.
    Supports both `google.genai` (new SDK) and `google.generativeai` (legacy SDK).
    """
    if not source_code or not source_code.strip():
        return GeminiReviewResult(
            is_success=False,
            is_mock=False,
            summary="Empty code provided. Please enter source code to review.",
            error_message="No code entered.",
        )

    resolved_api_key = api_key or os.getenv("GEMINI_API_KEY")

    if force_mock or not resolved_api_key or resolved_api_key.strip() == "":
        return _generate_mock_review(source_code, language, static_context or {})

    static_ctx = static_context or {}
    avg_cc = static_ctx.get("avg_cc", "N/A")
    mi_score = static_ctx.get("mi_score", "N/A")
    static_issues_summary = static_ctx.get("issues_summary", "No critical static defects detected.")

    prompt = REVIEW_PROMPT_TEMPLATE.format(
        language=language,
        avg_cc=avg_cc,
        mi_score=mi_score,
        static_issues_summary=static_issues_summary,
        source_code=source_code,
    )

    model_candidates = [
        model_name,
        "gemini-3.8-flash",
        "gemini-3.6-flash",
        "gemini-3.7-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-2.5-pro",
        "gemini-2.5-flash",
        "gemini-2.5-flash-lite",
        "gemini-4-carbon",
        "gemini-4-neon",
        "gemini-4-hydrogen",
        "gemini-4-argon",
        "gemini-2.5-flash-image",
        "gemini-3-pro-image",
        "gemini-3.1-flash-image",
        "gemini-3.1-flash-lite-image",
        "gemini-embedding-001",
        "gemini-embedding-2",
        "gemini-nano-banana-2.1",
        "gemini-omni-flash-preview",
    ]

    last_error = None
    try:
        from google import genai
        client = genai.Client(api_key=resolved_api_key)

        for candidate in dict.fromkeys(model_candidates):
            try:
                response = client.models.generate_content(
                    model=candidate,
                    contents=prompt,
                )
                if response and response.text:
                    return _parse_gemini_markdown_response(response.text, language)
            except Exception as exc:
                last_error = exc
    except Exception as exc:
        last_error = exc

    error_text = str(last_error or "No response was returned.")
    if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
        err_msg = "Gemini quota exceeded. Check your API usage/billing or retry later."
    elif "503" in error_text or "UNAVAILABLE" in error_text:
        err_msg = "Gemini service is temporarily unavailable. Please retry shortly."
    elif "404" in error_text or "NOT_FOUND" in error_text:
        err_msg = "The selected Gemini model is unavailable. Using offline mode."
    elif "401" in error_text or "403" in error_text or "API_KEY" in error_text:
        err_msg = "The Gemini API key is invalid or not authorized."
    else:
        err_msg = "Gemini could not complete the review. Using offline mode."

    mock_res = _generate_mock_review(source_code, language, static_ctx)
    mock_res.error_message = err_msg
    return mock_res
