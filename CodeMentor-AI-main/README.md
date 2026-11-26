# 🛡️ CodeMentor AI – AI-Powered Code Reviewer & Static Analysis Dashboard

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Google Gemini API](https://img.shields.io/badge/Google_Gemini-2.0_Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com/)
[![Radon](https://img.shields.io/badge/Radon-Metrics-4CAF50?style=for-the-badge)](https://radon.readthedocs.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

> **Final Year B.Tech IT Capstone Project**  
> GitHub Repository: [siddharthsaxena042-stack/Code-Mentor-AI](https://github.com/siddharthsaxena042-stack/Code-Mentor-AI)

---

## 📌 Project Overview

**CodeMentor AI** is an enterprise-grade developer assistance application designed to review, analyze, and automatically refactor source code across multiple programming languages. It unites **Deterministic Static Code Analysis** (Python AST, Radon Metrics, and Regular Expression Pattern Rules) with **Google Gemini Large Language Models (LLM)** to deliver instant, actionable code audits.

The application evaluates code structure, calculates **Cyclomatic Complexity ($CC$)**, computes the **Maintainability Index ($MI$)**, catches **Security Anti-Patterns and Leaked Secrets**, computes a normalized **0–100 Code Quality Score**, and generates production-ready, refactored code with side-by-side visual diff comparisons.

---

## 🚀 Key Highlights & Features

| Feature | Description |
| :--- | :--- |
| 🤖 **AI Code Review via Gemini** | Leverages Google Gemini 2.0 / 1.5 Flash to identify subtle logic bugs, race conditions, edge cases, and performance bottlenecks. |
| 🌳 **Python AST Deep Tree Parsing** | Inspects Abstract Syntax Tree nodes for bare `except:` clauses, wildcard imports, dangerous calls (`eval`, `exec`, `os.system`), and missing docstrings. |
| 📈 **Radon Cyclomatic Complexity** | Computes control-flow graph branch complexity per function with letter grades ($A$ through $F$). |
| 🛠️ **Maintainability Index ($MI$)** | Calculates Halstead Volume and LOC maintainability ratings on a 0–100 scale. |
| 🔒 **Security & Secret Leak Scanner** | Pattern matching for AWS credentials, hardcoded API keys, JWTs, SQL Injections, and buffer overflow vulnerabilities. |
| 📊 **5-Pillar Quality Scoring (0–100)** | Weighted evaluation across *Security*, *Maintainability*, *Complexity*, *Reliability*, and *Readability* rendered in an interactive Plotly Radar Chart. |
| ✨ **Side-by-Side Refactoring & Git Diff** | View original vs. AI-optimized code with unified git diff highlighting. |
| 💻 **Integrated Code Studio** | Multi-theme code editor with line numbers, syntax highlighting, and sample snippet loading. |
| 🌐 **Multi-Language Support** | Full support for **Python, JavaScript, TypeScript, Java, C++, C, Go, Rust, PHP, SQL, HTML/CSS**. |
| 📄 **One-Click Audit Report Export** | Download comprehensive audit reports in **PDF, Markdown, JSON**, and download the refactored code file. |
| 🧪 **Offline / Presentation Demo Mode** | Built-in mock AI engine for viva/presentation defense without internet or API key dependencies. |

---

## 🏛️ System Architecture

```mermaid
flowchart TB
    subgraph UI ["Client Layer (Streamlit Dashboard)"]
        Editor["💻 Code Studio (Editor & File Upload)"]
        Samples["🧪 Quick Demo Snippets (Python, JS, Java, C++)"]
        RadarView["🕸️ 5-Pillar Radar & Metric Cards"]
        DiffView["🔍 Side-by-Side Diff Viewer"]
        ExportView["📥 Report Exporter (PDF / JSON / MD)"]
    end

    subgraph Controller ["Application Controller & Pipeline"]
        Pipeline["Core Analysis Pipeline (app.py)"]
    end

    subgraph StaticEngine ["Static Analysis & Metrics Engines"]
        ASTEng["🌳 Python AST Analyzer (Syntax, Imports, Scope)"]
        RadonEng["📈 Radon Engine (Cyclomatic Complexity, MI, Halstead)"]
        RegexEng["🛡️ Regex Rule Engine (Secrets, SQLi, Smells)"]
    end

    subgraph ScoringEngine ["Deterministic Scoring Algorithm"]
        Scorer["📊 0-100 Quality Scorer & Letter Grade Allocator"]
    end

    subgraph AIEngine ["AI Intelligence Layer (Google Gemini)"]
        GeminiClient["🤖 Google GenAI SDK (gemini-2.0-flash)"]
        PromptEng["📝 Structured Prompt Builder (Static Context Injection)"]
        MockFallback["🧪 Offline Mock Engine (Fallback)"]
    end

    Editor & Samples --> Pipeline
    Pipeline --> ASTEng & RadonEng & RegexEng
    ASTEng & RadonEng & RegexEng --> Scorer
    Scorer --> RadarView
    Pipeline --> PromptEng --> GeminiClient
    GeminiClient -.->|Fallback if no Key| MockFallback
    GeminiClient & MockFallback --> DiffView
    Scorer & GeminiClient --> ExportView
```

---

## 🧮 Mathematical Formulations

### 1. Cyclomatic Complexity ($CC$)
Based on Thomas McCabe's graph-theoretic model:
$$CC = E - N + 2P$$
Where:
- $E$ = Number of edges in the control-flow graph.
- $N$ = Number of nodes in the control-flow graph.
- $P$ = Number of connected components (typically $P=1$).

### 2. Maintainability Index ($MI$)
Calculated according to the SEI / Radon formulation:
$$MI = \max\left(0, \frac{171 - 5.2 \times \ln(V) - 0.23 \times CC - 16.2 \times \ln(LOC) + \text{CommentBoost}}{171} \times 100\right)$$
Where $V$ is Halstead Volume, $CC$ is Cyclomatic Complexity, and $LOC$ is Lines of Code.

### 3. Overall Code Quality Score ($Q$)
A weighted composite metric over 5 critical dimensions:
$$Q = 0.25 \cdot S_{\text{sec}} + 0.20 \cdot S_{\text{maint}} + 0.20 \cdot S_{\text{comp}} + 0.20 \cdot S_{\text{rel}} + 0.15 \cdot S_{\text{read}}$$

---

## 📂 Project Directory Structure

```
CodeMentor-AI/
├── .env.example                   # Environment variable template
├── .gitignore                      # Git exclusion rules
├── requirements.txt                # Pinned dependencies
├── README.md                       # Complete project documentation & viva guide
├── config.py                       # Global settings, themes, and thresholds
├── app.py                          # Streamlit application main dashboard
├── core/
│   ├── __init__.py
│   ├── ast_analyzer.py             # AST tree walker & syntax auditor
│   ├── complexity_analyzer.py      # Radon CC, MI & multi-language complexity estimator
│   ├── regex_rules.py              # Pattern engine for secrets and anti-patterns
│   ├── quality_scorer.py           # 0-100 score & 5-pillar calculation
│   ├── gemini_reviewer.py          # Gemini AI API integration & mock engine
│   └── report_generator.py         # PDF, Markdown, and JSON report generator
├── utils/
│   ├── __init__.py
│   ├── language_detector.py        # Language syntax mappings & auto-detection
│   ├── sample_snippets.py          # Pre-built test snippets for live demonstrations
│   └── ui_components.py            # CSS stylesheets, Plotly radar charts, and widgets
└── tests/
    ├── __init__.py
    ├── test_ast_analyzer.py        # AST unit tests
    ├── test_complexity.py          # Complexity unit tests
    ├── test_quality_scorer.py      # Scoring algorithm tests
    └── test_gemini_reviewer.py     # Gemini mock & fallback tests
```

---

## 🛠️ Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com/siddharthsaxena042-stack/Code-Mentor-AI
cd CodeMentor-AI
```

### 2. Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (Optional)
Get a free Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/apikey).
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Add your key to `.env`:
```ini
GEMINI_API_KEY=your_actual_gemini_api_key_here
GEMINI_MODEL=gemini-2.0-flash
```
*(Note: You can also enter the API key directly in the web UI sidebar at runtime, or enable the Offline Demo Mode).*

### 5. Launch the Application

**Option A: 1-Click Launcher (Easiest)**
- Simply double-click **`run.bat`** in File Explorer, or run in terminal:
  ```powershell
  .\run.bat
  ```
- Or run with PowerShell:
  ```powershell
  .\start.ps1
  ```

**Option B: Standard Streamlit Command**
```bash
streamlit run app.py
# or
python -m streamlit run app.py
```
The dashboard will open automatically at `http://localhost:8501`.

---

## 🧪 Running Unit Tests

To execute the automated test suite and verify all analysis engines:
```bash
pytest -v
```

---

## 🎓 Viva & Final Year Project Defense Q&A

### Q1: Why combine Static Analysis (AST/Radon) with LLMs (Gemini)?
> **Answer:** Large Language Models excel at understanding context, semantic nuance, and explaining complex logic, but can occasionally hallucinate or generate non-deterministic results. Static analysis (AST, Radon, Regex) is 100% deterministic, mathematically verifiable, and fast. By feeding static analysis metrics *into* Gemini's context prompt, CodeMentor AI achieves both mathematical accuracy and intelligent AI explanations.

### Q2: What is the significance of the Python AST (Abstract Syntax Tree)?
> **Answer:** The AST parses Python source code into a hierarchical grammatical tree. Unlike naive string searching, AST lets us programmatically traverse actual code constructs (e.g. `ast.FunctionDef`, `ast.Call`, `ast.ExceptHandler`). This allows CodeMentor AI to accurately detect dangerous function invocations (`eval`, `exec`), bare exception handling, and missing docstrings without false positives from comments or strings.

### Q3: How is Cyclomatic Complexity calculated for non-Python languages?
> **Answer:** For Python, we use the industry-standard `radon` library. For other languages (JavaScript, Java, C++, Go, etc.), CodeMentor AI implements a regex-based decision-point token counter ($CC = \text{Branching Keywords} + 1$), measuring decision gates (`if`, `for`, `while`, `catch`, `&&`, `||`, ternary `? :`).

### Q4: How are secrets and security vulnerabilities detected?
> **Answer:** CodeMentor AI utilizes a multi-language regular expression engine that scans for known token entropies and credential patterns (e.g., AWS Access Keys `AKIA...`, JWTs `eyJ...`, private key headers, and SQL string concatenation anti-patterns).

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for more information.

---

## 👨‍💻 Acknowledgments

- **Repository:** [CodeMentor-AI](https://github.com/siddharthsaxena042-stack/Code-Mentor-AI)
