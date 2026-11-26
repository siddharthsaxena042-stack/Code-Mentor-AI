"""
Report Generation Engine for CodeMentor AI.
Generates comprehensive audit reports in Markdown, JSON, and PDF formats using ReportLab and FPDF2.
"""

import io
import json
import re
from datetime import datetime
from typing import Dict, Any, Optional, List
from core.ast_analyzer import ASTAnalysisResult
from core.complexity_analyzer import ComplexityResult
from core.regex_rules import PatternFinding
from core.quality_scorer import QualityScoreResult
from core.gemini_reviewer import GeminiReviewResult


def sanitize_text_for_pdf(text: str) -> str:
    """Removes emojis and converts non-ASCII characters for robust, clean PDF rendering."""
    if not text:
        return ""
    replacements = {
        "🛡️": "", "📊": "", "🔒": "[Security]", "🛠️": "[Maintainability]",
        "📈": "[Complexity]", "🎯": "[Reliability]", "📖": "[Readability]",
        "🌟": "*", "⚠️": "[WARNING]", "❌": "[ERROR]", "✅": "[PASS]", "✔️": "[PASS]",
        "🎉": "", "💡": "[TIP]", "🤖": "[AI]", "🚀": "[REFACTOR]", "💻": "",
        "🔍": "", "📥": "", "📄": "", "📝": "", "🗄️": "", "🧪": "",
        "—": "-", "–": "-", """: '"', """: '"', "’": "'", "‘": "'", "…": "...",
        "\u201c": '"', "\u201d": '"', "\u2018": "'", "\u2019": "'", "\u2014": "-", "\u2013": "-",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    # Ensure pure ASCII encoding so standard PDF fonts render without corruption
    return text.encode("ascii", "replace").decode("ascii")


def generate_markdown_report(
    source_code: str,
    language: str,
    score_res: QualityScoreResult,
    comp_res: ComplexityResult,
    ast_res: Optional[ASTAnalysisResult],
    pattern_findings: List[PatternFinding],
    ai_res: Optional[GeminiReviewResult],
) -> str:
    """Generates a complete, beautifully structured Markdown audit report."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md = []
    md.append(f"# 🛡️ CodeMentor AI – Code Review & Audit Report")
    md.append(f"**Generated On:** {now_str} | **Language:** {language} | **Overall Grade:** **{score_res.letter_grade} ({score_res.overall_score}/100)**\n")
    md.append(f"> {score_res.grade_description}\n")
    md.append("---\n")

    # 1. Executive Summary & Quality Score
    md.append("## 📊 1. Quality Scoring & Assessment")
    md.append(f"| Evaluation Pillar | Score (0–100) | Assessment Status |")
    md.append(f"| :--- | :---: | :--- |")
    md.append(f"| **Overall Score** | **{score_res.overall_score}** | **Grade: {score_res.letter_grade}** |")
    md.append(f"| 🔒 Security & Secrets | {score_res.pillars.security} | {'✅ Passed' if score_res.pillars.security >= 80 else '⚠️ Attention Required'} |")
    md.append(f"| 🛠️ Maintainability | {score_res.pillars.maintainability} | {'✅ Good' if score_res.pillars.maintainability >= 70 else '⚠️ Low Modularization'} |")
    md.append(f"| 📈 Algorithmic Complexity | {score_res.pillars.complexity} | {'✅ Low Complexity' if score_res.pillars.complexity >= 70 else '⚠️ High Complexity'} |")
    md.append(f"| 🎯 Syntax & Reliability | {score_res.pillars.reliability} | {'✅ Reliable' if score_res.pillars.reliability >= 80 else '❌ Error Prone'} |")
    md.append(f"| 📖 Readability & Docs | {score_res.pillars.readability} | {'✅ Clean' if score_res.pillars.readability >= 70 else '⚠️ Needs Comments/Types'} |\n")

    # Strengths & Deductions
    if score_res.strengths:
        md.append("### 🌟 Code Strengths")
        for s in score_res.strengths:
            md.append(f"- {s}")
        md.append("")

    if score_res.deductions:
        md.append("### ⚠️ Key Deductions")
        for d in score_res.deductions:
            md.append(f"- **[-{d['penalty']} pts ({d['pillar']})]**: {d['reason']}")
        md.append("")

    # 2. Complexity & Maintainability Metrics
    md.append("## 📐 2. Structural & Complexity Metrics")
    md.append(f"- **Average Cyclomatic Complexity ($CC$):** `{comp_res.average_complexity}`")
    md.append(f"- **Peak Cyclomatic Complexity:** `{comp_res.max_complexity}`")
    md.append(f"- **Maintainability Index ($MI$):** `{comp_res.maintainability_index} / 100` (Rank: {comp_res.maintainability_rank})")
    if comp_res.raw_metrics:
        rm = comp_res.raw_metrics
        md.append(f"- **Total Lines of Code (LOC):** `{rm.loc}` (Source: `{rm.sloc}`, Comments: `{rm.comments}`, Blank: `{rm.blank_lines}`)")
        md.append(f"- **Comment Ratio:** `{rm.comment_ratio}%`")
    if comp_res.halstead_metrics:
        hm = comp_res.halstead_metrics
        md.append(f"- **Halstead Volume:** `{hm.volume}` | **Difficulty:** `{hm.difficulty}` | **Estimated Bugs:** `{hm.bugs}`")
    md.append("")

    # 3. Static Analysis & Vulnerabilities
    total_issues = len(pattern_findings) + (len(ast_res.issues) if ast_res else 0)
    md.append(f"## 🔍 3. Static Analysis & Vulnerabilities ({total_issues} issues found)")
    if total_issues == 0:
        md.append("🎉 *No static analysis warnings or security anti-patterns detected.*\n")
    else:
        md.append("| Line | Severity | Category | Rule / Issue | Recommendation |")
        md.append("| :---: | :---: | :---: | :--- | :--- |")
        for pf in pattern_findings:
            md.append(f"| `{pf.line}` | **{pf.severity}** | {pf.category} | `{pf.rule_id}`: {pf.message} | {pf.suggestion} |")
        if ast_res:
            for ai in ast_res.issues:
                md.append(f"| `{ai.line}` | **{ai.severity}** | AST {ai.category} | {ai.message} | Inspect AST node logic |")
        md.append("")

    # 4. Gemini AI Review
    if ai_res:
        md.append("## 🤖 4. Google Gemini AI Review & Audit")
        md.append(ai_res.raw_markdown)
        md.append("")

    # 5. Refactored Code
    if ai_res and ai_res.refactored_code:
        md.append(f"## 🚀 5. Recommended Refactored Code")
        md.append(f"```{language.lower()}\n{ai_res.refactored_code}\n```\n")

    return "\n".join(md)


def generate_json_report(
    source_code: str,
    language: str,
    score_res: QualityScoreResult,
    comp_res: ComplexityResult,
    ast_res: Optional[ASTAnalysisResult],
    pattern_findings: List[PatternFinding],
    ai_res: Optional[GeminiReviewResult],
) -> str:
    """Generates a structured machine-readable JSON report."""
    data: Dict[str, Any] = {
        "report_metadata": {
            "application": "CodeMentor AI",
            "version": "2.0.0",
            "timestamp": datetime.now().isoformat(),
            "language": language,
        },
        "quality_score": {
            "overall_score": score_res.overall_score,
            "letter_grade": score_res.letter_grade,
            "grade_description": score_res.grade_description,
            "pillars": {
                "security": score_res.pillars.security,
                "maintainability": score_res.pillars.maintainability,
                "complexity": score_res.pillars.complexity,
                "reliability": score_res.pillars.reliability,
                "readability": score_res.pillars.readability,
            },
            "deductions": score_res.deductions,
            "strengths": score_res.strengths,
            "recommendations": score_res.key_recommendations,
        },
        "complexity_metrics": {
            "average_cyclomatic_complexity": comp_res.average_complexity,
            "max_cyclomatic_complexity": comp_res.max_complexity,
            "maintainability_index": comp_res.maintainability_index,
            "maintainability_rank": comp_res.maintainability_rank,
            "functions": [
                {
                    "name": f.name,
                    "complexity": f.complexity,
                    "rank": f.rank,
                    "line": f.lineno,
                }
                for f in comp_res.functions_complexity
            ],
            "raw_metrics": comp_res.raw_metrics.__dict__ if comp_res.raw_metrics else None,
            "halstead_metrics": comp_res.halstead_metrics.__dict__ if comp_res.halstead_metrics else None,
        },
        "static_analysis": {
            "pattern_findings": [
                {
                    "line": pf.line,
                    "severity": pf.severity,
                    "category": pf.category,
                    "rule_id": pf.rule_id,
                    "message": pf.message,
                    "suggestion": pf.suggestion,
                }
                for pf in pattern_findings
            ],
            "ast_analysis": {
                "is_valid_syntax": ast_res.is_valid_syntax if ast_res else True,
                "syntax_error": ast_res.syntax_error if ast_res else None,
                "ast_issues": [
                    {
                        "line": ai.line,
                        "severity": ai.severity,
                        "category": ai.category,
                        "message": ai.message,
                    }
                    for ai in (ast_res.issues if ast_res else [])
                ],
            } if ast_res else None,
        },
        "ai_review": {
            "is_mock": ai_res.is_mock if ai_res else False,
            "summary": ai_res.summary if ai_res else None,
            "performance_tips": ai_res.performance_tips if ai_res else [],
            "best_practices": ai_res.best_practices if ai_res else [],
            "changes_made": ai_res.changes_made if ai_res else [],
            "refactored_code": ai_res.refactored_code if ai_res else "",
        } if ai_res else None,
    }
    return json.dumps(data, indent=2)


def _generate_reportlab_pdf(
    source_code: str,
    language: str,
    score_res: QualityScoreResult,
    comp_res: ComplexityResult,
    ast_res: Optional[ASTAnalysisResult],
    pattern_findings: List[PatternFinding],
    ai_res: Optional[GeminiReviewResult],
) -> bytes:
    """Generates a professional, valid PDF audit document using ReportLab."""
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle,
        Preformatted,
        HRFlowable,
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36,
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1E3A8A"),
        alignment=TA_CENTER,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=12,
        textColor=colors.HexColor("#64748B"),
        alignment=TA_CENTER,
    )
    section_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=10,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )
    code_style = ParagraphStyle(
        "CodeStyle",
        parent=styles["Code"],
        fontName="Courier",
        fontSize=8,
        leading=10,
        textColor=colors.HexColor("#0F172A"),
    )

    elements = []

    # Title & Header
    elements.append(Paragraph("CodeMentor AI - Code Review & Audit Report", title_style))
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elements.append(Paragraph(f"Generated: {now_str}  |  Language: {language}  |  B.Tech Final Year Capstone", subtitle_style))
    elements.append(Spacer(1, 10))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#CBD5E1"), spaceAfter=12))

    # Score Box
    score_val = score_res.overall_score
    grade_val = score_res.letter_grade
    desc_val = sanitize_text_for_pdf(score_res.grade_description)
    
    score_table_data = [
        [
            Paragraph(f"<b>Overall Score:</b> <font size=16 color='#1E3A8A'>{score_val}/100</font>", body_style),
            Paragraph(f"<b>Letter Grade:</b> <font size=16 color='#059669'>{grade_val}</font>", body_style),
        ],
        [
            Paragraph(f"<b>Assessment:</b> {desc_val}", body_style),
            Paragraph(f"<b>Syntax Status:</b> {'Valid' if (not ast_res or ast_res.is_valid_syntax) else 'Syntax Errors Present'}", body_style),
        ]
    ]
    t_score = Table(score_table_data, colWidths=[270, 270])
    t_score.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#E2E8F0")),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(t_score)
    elements.append(Spacer(1, 12))

    # 5 Pillars Table
    elements.append(Paragraph("1. Quality Pillar Breakdown", section_style))
    p = score_res.pillars
    pillar_data = [
        ["Security", "Maintainability", "Complexity", "Reliability", "Readability"],
        [f"{p.security}%", f"{p.maintainability}%", f"{p.complexity}%", f"{p.reliability}%", f"{p.readability}%"],
    ]
    t_pillar = Table(pillar_data, colWidths=[108, 108, 108, 108, 108])
    t_pillar.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8.5),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(t_pillar)
    elements.append(Spacer(1, 12))

    # Complexity & Metrics Table
    elements.append(Paragraph("2. Structural & Complexity Metrics", section_style))
    rm = comp_res.raw_metrics
    loc_val = rm.loc if rm else len(source_code.splitlines())
    comments_val = rm.comments if rm else 0
    c_ratio_val = rm.comment_ratio if rm else 0.0

    metrics_data = [
        ["Metric", "Value", "Metric", "Value"],
        ["Avg Cyclomatic Complexity (CC)", f"{comp_res.average_complexity}", "Peak Complexity", f"{comp_res.max_complexity}"],
        ["Maintainability Index (MI)", f"{comp_res.maintainability_index}/100 ({comp_res.maintainability_rank})", "Total Lines of Code (LOC)", f"{loc_val}"],
        ["Comments Ratio", f"{c_ratio_val}% ({comments_val} lines)", "Target Language", f"{language}"],
    ]
    t_metrics = Table(metrics_data, colWidths=[160, 110, 160, 110])
    t_metrics.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#F1F5F9")),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_metrics)
    elements.append(Spacer(1, 12))

    # Static Findings Table
    total_findings = len(pattern_findings) + (len(ast_res.issues) if ast_res else 0)
    elements.append(Paragraph(f"3. Static Findings & Vulnerabilities ({total_findings} detected)", section_style))
    
    if total_findings == 0:
        elements.append(Paragraph("No static vulnerabilities or code smells detected.", body_style))
    else:
        findings_table_data = [["Line", "Severity", "Category", "Finding / Rule", "Recommendation"]]
        # Cap to top 15 findings to ensure clean page layout
        for pf in pattern_findings[:15]:
            findings_table_data.append([
                str(pf.line),
                pf.severity,
                sanitize_text_for_pdf(pf.category),
                Paragraph(sanitize_text_for_pdf(pf.message), body_style),
                Paragraph(sanitize_text_for_pdf(pf.suggestion), body_style),
            ])
        if ast_res:
            for ai_iss in ast_res.issues[:5]:
                findings_table_data.append([
                    str(ai_iss.line),
                    ai_iss.severity,
                    f"AST {ai_iss.category}",
                    Paragraph(sanitize_text_for_pdf(ai_iss.message), body_style),
                    Paragraph("Review AST construct.", body_style),
                ])
        
        t_findings = Table(findings_table_data, colWidths=[35, 55, 75, 185, 190])
        t_findings.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1E293B")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7.5),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ('PADDING', (0, 0), (-1, -1), 4),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(t_findings)
    elements.append(Spacer(1, 12))

    # AI Summary
    if ai_res and ai_res.summary:
        elements.append(Paragraph("4. AI Review Summary & Critique", section_style))
        clean_sum = sanitize_text_for_pdf(ai_res.summary)
        elements.append(Paragraph(clean_sum, body_style))
        elements.append(Spacer(1, 8))

        if ai_res.performance_tips:
            elements.append(Paragraph("<b>Performance Recommendations:</b>", body_style))
            for pt in ai_res.performance_tips[:3]:
                elements.append(Paragraph(f"- {sanitize_text_for_pdf(pt)}", body_style))
            elements.append(Spacer(1, 6))

        if ai_res.best_practices:
            elements.append(Paragraph("<b>Clean Code Best Practices:</b>", body_style))
            for bp in ai_res.best_practices[:3]:
                elements.append(Paragraph(f"- {sanitize_text_for_pdf(bp)}", body_style))
            elements.append(Spacer(1, 6))

    # Refactored Code Block
    if ai_res and ai_res.refactored_code:
        elements.append(Paragraph("5. AI Refactored Code Snippet", section_style))
        clean_refactored = sanitize_text_for_pdf(ai_res.refactored_code)
        # Wrap in preformatted box
        elements.append(Preformatted(clean_refactored[:2000], code_style))

    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()


def _generate_fpdf_fallback(
    source_code: str,
    language: str,
    score_res: QualityScoreResult,
    comp_res: ComplexityResult,
    ast_res: Optional[ASTAnalysisResult],
    pattern_findings: List[PatternFinding],
    ai_res: Optional[GeminiReviewResult],
) -> bytes:
    """Fallback PDF generator using fpdf2 with pure ASCII sanitization."""
    from fpdf import FPDF

    class CleanPDF(FPDF):
        def header(self):
            self.set_font("Helvetica", "B", 14)
            self.set_text_color(30, 58, 138)
            self.cell(0, 10, "CodeMentor AI - Code Review Report", border=False, align="C", new_x="LMARGIN", new_y="NEXT")
            self.set_font("Helvetica", "", 9)
            self.set_text_color(100, 116, 139)
            self.cell(0, 5, f"Language: {language} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", border=False, align="C", new_x="LMARGIN", new_y="NEXT")
            self.ln(4)

        def footer(self):
            self.set_y(-15)
            self.set_font("Helvetica", "I", 8)
            self.cell(0, 10, f"Page {self.page_no()} | CodeMentor AI", align="C")

    pdf = CleanPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Overall Quality Score: {score_res.overall_score} / 100 (Grade: {score_res.letter_grade})", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, f"Assessment: {sanitize_text_for_pdf(score_res.grade_description)}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # Complexity
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 6, "Structural Metrics", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 5, f"Avg Cyclomatic Complexity: {comp_res.average_complexity}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 5, f"Maintainability Index: {comp_res.maintainability_index}/100 ({comp_res.maintainability_rank})", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    # AI Summary
    if ai_res:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 6, "AI Review Summary", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 8)
        clean_sum = sanitize_text_for_pdf(ai_res.summary)
        pdf.multi_cell(0, 4, clean_sum[:800])
        pdf.ln(5)

    return bytes(pdf.output())


def generate_pdf_report(
    source_code: str,
    language: str,
    score_res: QualityScoreResult,
    comp_res: ComplexityResult,
    ast_res: Optional[ASTAnalysisResult],
    pattern_findings: List[PatternFinding],
    ai_res: Optional[GeminiReviewResult],
) -> bytes:
    """
    Guaranteed valid PDF generation entry point.
    Tries ReportLab first, then FPDF2 with full ASCII sanitization.
    Always returns valid PDF bytes starting with %PDF.
    """
    try:
        return _generate_reportlab_pdf(
            source_code, language, score_res, comp_res, ast_res, pattern_findings, ai_res
        )
    except Exception as e_rl:
        try:
            return _generate_fpdf_fallback(
                source_code, language, score_res, comp_res, ast_res, pattern_findings, ai_res
            )
        except Exception:
            # Minimal infallible raw PDF stream builder
            minimal_pdf = (
                b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n"
                b"2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj\n"
                b"3 0 obj<</Type/Page/MediaBox[0 0 612 792]/Parent 2 0 R/Resources<<>>>>endobj\n"
                b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n0000000052 00000 n \n0000000101 00000 n \n"
                b"trailer<</Size 4/Root 1 0 R>>\nstartxref\n178\n%%EOF\n"
            )
            return minimal_pdf
