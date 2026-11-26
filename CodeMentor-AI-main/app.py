"""
CodeMentor AI – Main Streamlit Application.
AI-Powered Code Reviewer, Static Analysis & Maintainability Dashboard.
"""

import os
import streamlit as st
from datetime import datetime

# Set page configuration FIRST before any other streamlit calls
st.set_page_config(
    page_title="CodeMentor AI – AI-Powered Code Reviewer",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Optional Streamlit Ace import with graceful fallback
try:
    from streamlit_ace import st_ace
    ACE_AVAILABLE = True
except ImportError:
    ACE_AVAILABLE = False

from config import (
    APP_NAME,
    APP_SUBTITLE,
    APP_VERSION,
    AVAILABLE_MODELS,
    DEFAULT_GEMINI_MODEL,
    SUPPORTED_LANGUAGES,
    EDITOR_THEMES,
)
from core.ast_analyzer import analyze_python_ast
from core.complexity_analyzer import analyze_complexity, estimate_asymptotic_complexity
from core.regex_rules import scan_code_patterns
from core.quality_scorer import calculate_quality_score
from core.gemini_reviewer import review_code_with_gemini
from core.report_generator import (
    generate_markdown_report,
    generate_json_report,
    generate_pdf_report,
)
from utils.language_detector import detect_language_from_code, get_language_meta
from utils.sample_snippets import SAMPLE_SNIPPETS
from utils.ui_components import (
    render_custom_css,
    create_pillar_radar_chart,
    create_complexity_chart,
    render_metric_card,
    render_badge,
    render_diff_view,
)


def initialize_session_state():
    """Initializes session state variables for persistence across reruns."""
    if "source_code" not in st.session_state:
        st.session_state.source_code = SAMPLE_SNIPPETS["Python: Buggy & Insecure (High Risk Demo)"]["code"]
    if "selected_language" not in st.session_state:
        st.session_state.selected_language = "Python"
    if "analysis_results" not in st.session_state:
        st.session_state.analysis_results = None
    if "ai_review_results" not in st.session_state:
        st.session_state.ai_review_results = None
    if "last_analyzed" not in st.session_state:
        st.session_state.last_analyzed = None


def run_full_analysis(source_code: str, language: str, api_key: str, model_name: str, force_mock: bool):
    """Executes the complete multi-stage analysis pipeline."""
    if not source_code or not source_code.strip():
        st.warning("⚠️ Please provide source code before running the review.")
        return

    try:
        with st.spinner("🔍 Running Static Analysis, AST Parsing & Complexity Engine..."):
            # 1. AST Analysis (Python)
            ast_result = None
            if language.lower() == "python":
                ast_result = analyze_python_ast(source_code)

            # 2. Complexity & Maintainability (Radon / Heuristic)
            comp_result = analyze_complexity(source_code, language)

            # 3. Regex & Pattern Scanner
            pattern_findings = scan_code_patterns(source_code, language)

            # 4. Quality Scoring & 5-Pillars
            score_result = calculate_quality_score(ast_result, comp_result, pattern_findings, language)

            st.session_state.analysis_results = {
                "ast": ast_result,
                "complexity": comp_result,
                "patterns": pattern_findings,
                "score": score_result,
                "language": language,
            }
    except Exception as exc:
        st.session_state.analysis_results = None
        st.session_state.ai_review_results = None
        st.error(f"Analysis could not be completed: {exc}")
        return

    # 5. Gemini AI Deep Review
    with st.spinner("🤖 Consulting Google Gemini AI for Deep Review & Refactoring..."):
        static_ctx = {
            "avg_cc": comp_result.average_complexity,
            "mi_score": comp_result.maintainability_index,
            "issues_summary": f"{len(pattern_findings)} static pattern issues detected.",
        }
        ai_result = review_code_with_gemini(
            source_code=source_code,
            language=language,
            api_key=api_key,
            model_name=model_name,
            static_context=static_ctx,
            force_mock=force_mock,
        )
        st.session_state.ai_review_results = ai_result
        st.session_state.last_analyzed = datetime.now().strftime("%H:%M:%S")

    st.success("✅ Analysis & AI Code Review completed successfully!")


def main():
    initialize_session_state()
    render_custom_css()

    # --- SIDEBAR CONFIGURATION ---
    with st.sidebar:
        st.markdown(f"## 🛡️ {APP_NAME}")
        st.caption(f"v{APP_VERSION} • {APP_SUBTITLE}")
        st.markdown("---")

        # 1. Quick Load Sample Demo Code
        st.markdown("### 🧪 Quick Demo Snippets")
        snippet_choice = st.selectbox(
            "Load Sample Code (for Viva / Presentation):",
            ["-- Select a Sample --"] + list(SAMPLE_SNIPPETS.keys()),
            help="Select pre-configured buggy or clean code to demonstrate CodeMentor AI live.",
        )
        if snippet_choice != "-- Select a Sample --":
            sample_data = SAMPLE_SNIPPETS[snippet_choice]
            if st.button("📥 Load Selected Snippet", use_container_width=True):
                st.session_state.source_code = sample_data["code"]
                st.session_state.selected_language = sample_data["language"]
                st.rerun()

        st.markdown("---")

        # 2. Language Selection
        st.markdown("### ⚙️ Language & Editor")
        lang_list = list(SUPPORTED_LANGUAGES.keys())
        current_lang_idx = lang_list.index(st.session_state.selected_language) if st.session_state.selected_language in lang_list else 0
        selected_lang = st.selectbox(
            "Programming Language:",
            lang_list,
            index=current_lang_idx,
            format_func=lambda x: f"{SUPPORTED_LANGUAGES[x]['icon']} {x}",
        )
        st.session_state.selected_language = selected_lang

        editor_theme = st.selectbox("Editor Theme:", EDITOR_THEMES, index=0)

        st.markdown("---")

        # 3. Gemini API Settings
        st.markdown("### 🤖 Google Gemini AI Settings")
        env_key = os.getenv("GEMINI_API_KEY", "")
        api_key_input = st.text_input(
            "Gemini API Key:",
            value=env_key,
            type="password",
            help="Enter your Google Gemini API key or set GEMINI_API_KEY in .env file.",
        )

        selected_model = st.selectbox(
            "Gemini Model:",
            AVAILABLE_MODELS,
            index=0,
        )

        force_mock_mode = st.checkbox(
            "Offline / Demo Mode (No API Key required)",
            value=(not bool(api_key_input)),
            help="Generates structured AI review without connecting to Gemini API. Ideal for offline presentations.",
        )

        st.markdown("---")

        # 4. Action Buttons
        analyze_btn = st.button("🚀 Run Full Review", type="primary", use_container_width=True)
        if st.button("🧹 Reset Code Editor", use_container_width=True):
            st.session_state.source_code = ""
            st.session_state.analysis_results = None
            st.session_state.ai_review_results = None
            st.rerun()

        st.markdown("---")
        st.markdown(
            """
            <div style='font-size: 0.8rem; color: #94a3b8; text-align: center;'>
                Developed for <b>B.Tech Final Year IT Capstone</b><br>
                Powered by Python AST, Radon & Gemini API
            </div>
            """,
            unsafe_allow_html=True,
        )

    # --- TOP HERO BANNER ---
    st.markdown(
        f"""
        <div class="hero-banner">
            <h1 class="hero-title">🛡️ {APP_NAME}</h1>
            <p class="hero-desc">
                Next-Generation AI Code Reviewer, Static Analysis Pipeline & Maintainability Auditor.<br>
                Evaluates syntax integrity, cyclomatic complexity, security vulnerabilities, and generates production-ready refactorings.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if analyze_btn:
        run_full_analysis(
            source_code=st.session_state.source_code,
            language=st.session_state.selected_language,
            api_key=api_key_input,
            model_name=selected_model,
            force_mock=force_mock_mode,
        )

    # --- MAIN NAVIGATION TABS ---
    tab_studio, tab_score, tab_ai, tab_complexity, tab_static, tab_export = st.tabs([
        "💻 Code Studio",
        "📊 Quality Scorecard",
        "🤖 AI Review & Refactoring",
        "📈 Complexity & Radon",
        "🔍 Static & AST Findings",
        "📥 Export Reports",
    ])

    # =======================================================
    # TAB 1: CODE STUDIO
    # =======================================================
    with tab_studio:
        st.markdown("### 💻 Source Code Studio")
        st.caption("Paste or upload source code below. Supports Python, JavaScript, Java, C++, Go, Rust, PHP, SQL, and more.")

        # File Uploader
        uploaded_file = st.file_uploader(
            "📂 Or upload a code file directly:",
            type=["py", "js", "ts", "java", "cpp", "c", "go", "rs", "php", "sql", "html", "css", "txt"],
            help="Upload your local script file for instant analysis.",
        )
        if uploaded_file is not None:
            try:
                uploaded_text = uploaded_file.read().decode("utf-8")
                st.session_state.source_code = uploaded_text
                st.info(f"Loaded file: `{uploaded_file.name}` ({len(uploaded_text.splitlines())} lines)")
            except Exception as e:
                st.error(f"Error reading uploaded file: {e}")

        lang_meta = get_language_meta(st.session_state.selected_language)

        # Code Editor Component
        if ACE_AVAILABLE:
            code_input = st_ace(
                value=st.session_state.source_code,
                language=lang_meta["ace_mode"],
                theme=editor_theme,
                keybinding="vscode",
                font_size=14,
                tab_size=4,
                show_gutter=True,
                show_print_margin=True,
                wrap=True,
                auto_update=True,
                height=450,
                key="ace_editor_widget",
            )
            st.session_state.source_code = code_input
        else:
            code_input = st.text_area(
                "Source Code Editor:",
                value=st.session_state.source_code,
                height=450,
                key="text_area_editor",
                help="Edit code directly. Install streamlit-ace for full syntax coloring.",
            )
            st.session_state.source_code = code_input

        # Code Quick Stats Ribbon
        lines_count = len(st.session_state.source_code.splitlines()) if st.session_state.source_code else 0
        char_count = len(st.session_state.source_code) if st.session_state.source_code else 0
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Lines", lines_count)
        with col2:
            st.metric("Total Characters", char_count)
        with col3:
            st.metric("Target Language", st.session_state.selected_language)
        with col4:
            st.metric("Analysis Engine", "AST + Radon + Gemini")

    # Check if analysis has been performed
    has_results = st.session_state.analysis_results is not None

    # =======================================================
    # TAB 2: QUALITY SCORECARD
    # =======================================================
    with tab_score:
        if not has_results:
            st.info("👈 Please click **'Run Full Review'** in the sidebar to generate quality scores.")
        else:
            score_data = st.session_state.analysis_results["score"]
            st.markdown("### 📊 Comprehensive Code Quality Scorecard")

            # Score Banner
            score_color = score_data.grade_color
            st.markdown(
                f"""
                <div class="score-hero-box" style="background: linear-gradient(135deg, {score_color}dd 0%, {score_color} 100%);">
                    <div style="font-size: 1.1rem; font-weight: 600; opacity: 0.9;">OVERALL CODE QUALITY SCORE</div>
                    <div style="font-size: 3.8rem; font-weight: 800; line-height: 1.1;">{score_data.overall_score} <span style="font-size: 1.8rem;">/ 100</span></div>
                    <div style="font-size: 1.8rem; font-weight: 800; margin-top: 4px;">Grade: {score_data.letter_grade}</div>
                    <div style="font-size: 1.05rem; margin-top: 6px; font-weight: 500;">{score_data.grade_description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # 5 Pillar Cards
            p1, p2, p3, p4, p5 = st.columns(5)
            with p1:
                render_metric_card("🔒 Security", f"{score_data.pillars.security}%", "Vulnerabilities & Secrets")
            with p2:
                render_metric_card("🛠️ Maintainability", f"{score_data.pillars.maintainability}%", "Refactoring Index")
            with p3:
                render_metric_card("📈 Complexity", f"{score_data.pillars.complexity}%", "Cyclomatic Control Flow")
            with p4:
                render_metric_card("🎯 Reliability", f"{score_data.pillars.reliability}%", "Syntax & Exception Safety")
            with p5:
                render_metric_card("📖 Readability", f"{score_data.pillars.readability}%", "Docs, Styles & Comments")

            st.markdown("---")

            # Radar Chart + Strengths & Deductions
            c_left, c_right = st.columns([1.1, 0.9])
            with c_left:
                st.markdown("#### 🕸️ 5-Pillar Radar Assessment")
                radar_fig = create_pillar_radar_chart(score_data.pillars)
                st.plotly_chart(radar_fig, use_container_width=True)

            with c_right:
                st.markdown("#### 🌟 Key Strengths")
                if score_data.strengths:
                    for s in score_data.strengths:
                        st.success(f"✔️ {s}")
                else:
                    st.write("No major architectural strengths recorded.")

                st.markdown("#### ⚠️ Primary Deductions")
                if score_data.deductions:
                    for d in score_data.deductions[:5]:
                        st.error(f"**[-{d['penalty']} pts ({d['pillar']})]**: {d['reason']}")
                else:
                    st.success("🎉 No significant score deductions found!")

    # =======================================================
    # TAB 3: AI CODE REVIEW & REFACTORING
    # =======================================================
    with tab_ai:
        if not st.session_state.ai_review_results:
            st.info("👈 Run the review to view Gemini AI's deep inspection, critique, and refactored code.")
        else:
            ai_data = st.session_state.ai_review_results
            if ai_data.is_mock:
                st.warning("ℹ️ Currently showing **Offline AI Mock Mode**. To activate live Gemini analysis, provide a valid Gemini API key in the sidebar.")

            if ai_data.error_message:
                st.error(f"⚠️ {ai_data.error_message}")

            st.markdown("### 🤖 Google Gemini AI Executive Summary")
            st.info(ai_data.summary)

            st.markdown("---")

            # Side-by-Side Code View (Original vs Refactored)
            st.markdown("### 🚀 Refactored & Production-Ready Code")
            col_orig, col_ref = st.columns(2)

            with col_orig:
                st.markdown("#### 📝 Original Submitted Code")
                original_time, original_space = estimate_asymptotic_complexity(
                    st.session_state.source_code,
                    st.session_state.selected_language,
                )
                st.markdown(
                    f"**Estimated Time:** `{original_time}` &nbsp;&nbsp; "
                    f"**Estimated Space:** `{original_space}`"
                )
                st.code(st.session_state.source_code, language=st.session_state.selected_language.lower())

            with col_ref:
                st.markdown("#### ✨ AI Refactored Code (Clean & Optimized)")
                if ai_data.refactored_code:
                    refactored_time, refactored_space = estimate_asymptotic_complexity(
                        ai_data.refactored_code,
                        st.session_state.selected_language,
                    )
                    st.markdown(
                        f"**Estimated Time:** `{refactored_time}` &nbsp;&nbsp; "
                        f"**Estimated Space:** `{refactored_space}`"
                    )
                    st.code(ai_data.refactored_code, language=st.session_state.selected_language.lower())
                else:
                    st.write("No refactored code block generated.")

            # Git Unified Diff Viewer
            with st.expander("🔍 View Unified Code Diff (Changes Comparison)", expanded=False):
                diff_text = render_diff_view(
                    st.session_state.source_code,
                    ai_data.refactored_code or st.session_state.source_code,
                    st.session_state.selected_language,
                )
                st.code(diff_text, language="diff")

            # AI Recommendations Breakdown
            col_ai1, col_ai2 = st.columns(2)
            with col_ai1:
                st.markdown("#### ⚡ Performance & Efficiency Tips")
                for tip in ai_data.performance_tips:
                    st.markdown(f"- 💡 {tip}")

            with col_ai2:
                st.markdown("#### 🎯 Best Practice & Clean Code Principles")
                for bp in ai_data.best_practices:
                    st.markdown(f"- 📐 {bp}")

            if ai_data.changes_made:
                st.markdown("#### 📋 List of Refactoring Modifications")
                for chg in ai_data.changes_made:
                    st.markdown(f"- 🛠️ {chg}")

    # =======================================================
    # TAB 4: COMPLEXITY & MAINTAINABILITY (RADON)
    # =======================================================
    with tab_complexity:
        if not has_results:
            st.info("👈 Run analysis to inspect Cyclomatic Complexity ($CC$), Maintainability Index ($MI$), and Halstead metrics.")
        else:
            comp_data = st.session_state.analysis_results["complexity"]
            st.markdown("### 📈 Complexity & Maintainability Analysis (Radon Engine)")

            # Metric Cards
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                render_metric_card("Average Complexity (CC)", f"{comp_data.average_complexity}", "Target: < 5.0")
            with m2:
                render_metric_card("Peak Complexity", f"{comp_data.max_complexity}", "Worst-case branch depth")
            with m3:
                render_metric_card("Maintainability Index (MI)", f"{comp_data.maintainability_index} / 100", f"Rank: {comp_data.maintainability_rank}")
            with m4:
                rm = comp_data.raw_metrics
                render_metric_card("Total LOC", f"{rm.loc if rm else 0}", f"Comments: {rm.comments if rm else 0} lines")

            st.markdown("---")

            # Function Complexity Table & Visualizer
            col_tbl, col_chart = st.columns([1, 1])

            with col_tbl:
                st.markdown("#### 📋 Complexity by Function / Method")
                if comp_data.functions_complexity:
                    table_data = [
                        {
                            "Function / Method": f.name,
                            "Line": f.lineno,
                            "Cyclomatic Complexity": f.complexity,
                            "Radon Rank": f.rank,
                        }
                        for f in comp_data.functions_complexity
                    ]
                    st.dataframe(table_data, use_container_width=True)
                else:
                    st.write("No distinct function definitions found. Evaluated as single script block.")

            with col_chart:
                st.markdown("#### 📊 Function Complexity Distribution")
                bar_fig = create_complexity_chart(comp_data.functions_complexity)
                if bar_fig:
                    st.plotly_chart(bar_fig, use_container_width=True)
                else:
                    st.info("Complexity chart requires at least one defined function.")

            # Halstead Metrics Expander
            if comp_data.halstead_metrics:
                hm = comp_data.halstead_metrics
                with st.expander("🔬 Halstead Software Science Metrics", expanded=False):
                    h1, h2, h3, h4 = st.columns(4)
                    with h1:
                        st.metric("Halstead Volume", f"{hm.volume}")
                    with h2:
                        st.metric("Difficulty", f"{hm.difficulty}")
                    with h3:
                        st.metric("Effort Score", f"{hm.effort}")
                    with h4:
                        st.metric("Estimated Bugs", f"{hm.bugs}")

    # =======================================================
    # TAB 5: STATIC ANALYSIS & AST FINDINGS
    # =======================================================
    with tab_static:
        if not has_results:
            st.info("👈 Run analysis to inspect AST structural details and static pattern findings.")
        else:
            ast_data = st.session_state.analysis_results["ast"]
            pattern_data = st.session_state.analysis_results["patterns"]

            st.markdown("### 🔍 Static Pattern Scanner & AST Diagnostics")

            # Syntax Status Banner
            if ast_data:
                if ast_data.is_valid_syntax:
                    st.success("✅ **Syntax Validation**: Python AST parsed successfully without syntax errors.")
                else:
                    st.error(f"❌ **Syntax Error Detected**: {ast_data.syntax_error} (Line {ast_data.syntax_error_line})")

            # Static Pattern Findings Table
            st.markdown("#### 🛡️ Pattern Rule Engine Findings")
            if pattern_data:
                for pf in pattern_data:
                    badge_html = render_badge(pf.severity, pf.severity)
                    st.markdown(
                        f"""
                        <div style="border-left: 4px solid #ef4444; padding: 10px 16px; margin-bottom: 12px; background: rgba(239, 68, 68, 0.05); border-radius: 4px;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <b>Line {pf.line}: {pf.message}</b>
                                {badge_html}
                            </div>
                            <div style="font-family: monospace; font-size: 0.85rem; color: #64748b; margin-top: 4px;">Snippet: <code>{pf.code_snippet}</code></div>
                            <div style="font-size: 0.85rem; color: #059669; margin-top: 4px;">💡 <b>Recommendation:</b> {pf.suggestion}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.success("🎉 No pattern vulnerabilities or security leaks detected by the rule engine!")

            # AST Deep Inspection
            if ast_data and ast_data.is_valid_syntax:
                with st.expander("🌳 Python AST Tree Structure & Metrics", expanded=False):
                    m = ast_data.metrics
                    c1, c2, c3, c4 = st.columns(4)
                    with c1:
                        st.metric("Total AST Nodes", ast_data.total_nodes)
                    with c2:
                        st.metric("Functions Count", m.get("total_functions", 0))
                    with c3:
                        st.metric("Classes Count", m.get("total_classes", 0))
                    with c4:
                        st.metric("Imports Count", m.get("total_imports", 0))

                    if ast_data.issues:
                        st.markdown("##### AST Structural Warnings")
                        for iss in ast_data.issues:
                            st.warning(f"Line {iss.line} [{iss.category}]: {iss.message}")

    # =======================================================
    # TAB 6: EXPORT & AUDIT REPORTS
    # =======================================================
    with tab_export:
        if not has_results:
            st.info("👈 Run analysis first to export comprehensive audit reports.")
        else:
            st.markdown("### 📥 Download Reviewed Code & Audit Reports")
            st.caption("Generate professional audit documentation for submission, CI/CD archiving, or academic defense.")

            score_res = st.session_state.analysis_results["score"]
            comp_res = st.session_state.analysis_results["complexity"]
            ast_res = st.session_state.analysis_results["ast"]
            pat_res = st.session_state.analysis_results["patterns"]
            ai_res = st.session_state.ai_review_results
            lang = st.session_state.selected_language
            lang_meta = get_language_meta(lang)

            md_content = generate_markdown_report(
                st.session_state.source_code, lang, score_res, comp_res, ast_res, pat_res, ai_res
            )
            json_content = generate_json_report(
                st.session_state.source_code, lang, score_res, comp_res, ast_res, pat_res, ai_res
            )
            pdf_bytes = generate_pdf_report(
                st.session_state.source_code, lang, score_res, comp_res, ast_res, pat_res, ai_res
            )

            col_d1, col_d2, col_d3, col_d4 = st.columns(4)

            with col_d1:
                st.download_button(
                    label="📄 Download PDF Audit Report",
                    data=pdf_bytes,
                    file_name=f"CodeMentor_Audit_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )

            with col_d2:
                st.download_button(
                    label="📝 Download Markdown Report",
                    data=md_content,
                    file_name=f"CodeMentor_Audit_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

            with col_d3:
                st.download_button(
                    label="🗄️ Download JSON Diagnostics",
                    data=json_content,
                    file_name=f"CodeMentor_Diagnostics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True,
                )

            with col_d4:
                refactored_source = ai_res.refactored_code if (ai_res and ai_res.refactored_code) else st.session_state.source_code
                st.download_button(
                    label="🚀 Download Refactored Code",
                    data=refactored_source,
                    file_name=f"refactored_code{lang_meta['extension']}",
                    mime="text/plain",
                    use_container_width=True,
                )

            st.markdown("---")
            st.markdown("#### 👁️ Report Preview (Markdown)")
            st.text_area("Audit Report Preview:", value=md_content, height=300)


if __name__ == "__main__":
    main()
