"""
Python AST (Abstract Syntax Tree) Analyzer.
Parses Python source code into syntax trees to detect structural patterns,
syntax errors, dangerous calls, and anti-patterns.
"""

import ast
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class ASTIssue:
    line: int
    col: int
    severity: str  # 'ERROR', 'WARNING', 'INFO'
    category: str  # 'Syntax', 'Security', 'Anti-Pattern', 'Design'
    message: str
    code_snippet: Optional[str] = None


@dataclass
class ASTFunctionInfo:
    name: str
    lineno: int
    end_lineno: int
    args_count: int
    has_docstring: bool
    is_async: bool
    is_recursive: bool
    complexity_nodes: int


@dataclass
class ASTClassInfo:
    name: str
    lineno: int
    end_lineno: int
    methods_count: int
    has_docstring: bool
    base_classes: List[str]


@dataclass
class ASTAnalysisResult:
    is_valid_syntax: bool
    syntax_error: Optional[str] = None
    syntax_error_line: Optional[int] = None
    syntax_error_col: Optional[int] = None
    total_nodes: int = 0
    functions: List[ASTFunctionInfo] = field(default_factory=list)
    classes: List[ASTClassInfo] = field(default_factory=list)
    imports: List[str] = field(default_factory=list)
    issues: List[ASTIssue] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)


class CodeMentorASTVisitor(ast.NodeVisitor):
    """Deep AST Visitor that inspects code architecture and detects bad practices."""

    DANGEROUS_FUNCTIONS = {
        "eval": "Use of 'eval()' allows arbitrary code execution. Avoid or replace with ast.literal_eval.",
        "exec": "Use of 'exec()' dynamically executes Python code, creating severe security risks.",
        "input": "Unvalidated 'input()' usage. Ensure proper sanitization and type conversion.",
        "__import__": "Dynamic '__import__' invocation can expose module loading vulnerabilities.",
    }

    DANGEROUS_MODULE_CALLS = {
        ("os", "system"): "Use of 'os.system()' can lead to command injection. Use 'subprocess.run' with safe args.",
        ("os", "popen"): "Use of 'os.popen()' is deprecated and vulnerable to injection.",
        ("pickle", "loads"): "Deserializing untrusted data with 'pickle.loads()' can execute arbitrary code.",
        ("pickle", "load"): "Loading untrusted pickle files can cause arbitrary code execution.",
        ("subprocess", "Popen"): "Ensure 'shell=False' when calling subprocess to prevent shell injection.",
        ("subprocess", "run"): "Ensure 'shell=False' unless strictly needed with trusted inputs.",
        ("subprocess", "call"): "Avoid shell invocation with untrusted parameters.",
    }

    def __init__(self, source_lines: List[str]):
        self.source_lines = source_lines
        self.functions: List[ASTFunctionInfo] = []
        self.classes: List[ASTClassInfo] = []
        self.imports: List[str] = []
        self.issues: List[ASTIssue] = []
        self.total_nodes = 0
        self.current_function_name: Optional[str] = None
        self.globals_used: List[str] = []

    def visit(self, node):
        self.total_nodes += 1
        super().visit(node)

    def _get_snippet(self, lineno: int) -> Optional[str]:
        if 1 <= lineno <= len(self.source_lines):
            return self.source_lines[lineno - 1].strip()
        return None

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._process_function(node, is_async=False)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._process_function(node, is_async=True)

    def _process_function(self, node, is_async: bool):
        prev_func = self.current_function_name
        self.current_function_name = node.name

        docstring = ast.get_docstring(node)
        has_doc = docstring is not None
        args_count = len(node.args.args)
        end_lineno = getattr(node, "end_lineno", node.lineno)
        func_length = end_lineno - node.lineno + 1

        # Check recursion
        is_recursive = False
        for sub_node in ast.walk(node):
            if isinstance(sub_node, ast.Call):
                if isinstance(sub_node.func, ast.Name) and sub_node.func.id == node.name:
                    is_recursive = True
                    break

        # Check node complexity within function
        comp_nodes = sum(
            1 for n in ast.walk(node) if isinstance(n, (ast.If, ast.While, ast.For, ast.ExceptHandler, ast.With, ast.Assert))
        )

        func_info = ASTFunctionInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=end_lineno,
            args_count=args_count,
            has_docstring=has_doc,
            is_async=is_async,
            is_recursive=is_recursive,
            complexity_nodes=comp_nodes,
        )
        self.functions.append(func_info)

        # Issues detection on function
        if not has_doc and not node.name.startswith("_"):
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="INFO",
                    category="Design",
                    message=f"Public function '{node.name}' is missing a docstring.",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )

        if args_count > 5:
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="WARNING",
                    category="Design",
                    message=f"Function '{node.name}' has too many parameters ({args_count} > 5). Consider grouping them in a dataclass or config object.",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )

        if func_length > 50:
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="WARNING",
                    category="Anti-Pattern",
                    message=f"Function '{node.name}' is {func_length} lines long (> 50 lines). Consider decomposing into modular helper functions.",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )

        self.generic_visit(node)
        self.current_function_name = prev_func

    def visit_ClassDef(self, node: ast.ClassDef):
        docstring = ast.get_docstring(node)
        methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        bases = []
        for b in node.bases:
            if isinstance(b, ast.Name):
                bases.append(b.id)
            elif isinstance(b, ast.Attribute):
                bases.append(f"{getattr(b.value, 'id', '')}.{b.attr}")

        class_info = ASTClassInfo(
            name=node.name,
            lineno=node.lineno,
            end_lineno=getattr(node, "end_lineno", node.lineno),
            methods_count=len(methods),
            has_docstring=docstring is not None,
            base_classes=bases,
        )
        self.classes.append(class_info)

        if not docstring:
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="INFO",
                    category="Design",
                    message=f"Class '{node.name}' is missing a docstring.",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )

        self.generic_visit(node)

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.append(alias.name)
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        module = node.module or ""
        for alias in node.names:
            if alias.name == "*":
                self.issues.append(
                    ASTIssue(
                        line=node.lineno,
                        col=node.col_offset,
                        severity="WARNING",
                        category="Anti-Pattern",
                        message=f"Wildcard import detected: 'from {module} import *'. Pollutes namespace and degrades maintainability.",
                        code_snippet=self._get_snippet(node.lineno),
                    )
                )
            self.imports.append(f"{module}.{alias.name}")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        # Check direct built-in calls like eval()
        if isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name in self.DANGEROUS_FUNCTIONS:
                self.issues.append(
                    ASTIssue(
                        line=node.lineno,
                        col=node.col_offset,
                        severity="ERROR" if func_name in ("eval", "exec") else "WARNING",
                        category="Security",
                        message=self.DANGEROUS_FUNCTIONS[func_name],
                        code_snippet=self._get_snippet(node.lineno),
                    )
                )
        # Check attribute calls like os.system()
        elif isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name):
                module_name = node.func.value.id
                method_name = node.func.attr
                if (module_name, method_name) in self.DANGEROUS_MODULE_CALLS:
                    self.issues.append(
                        ASTIssue(
                            line=node.lineno,
                            col=node.col_offset,
                            severity="ERROR",
                            category="Security",
                            message=self.DANGEROUS_MODULE_CALLS[(module_name, method_name)],
                            code_snippet=self._get_snippet(node.lineno),
                        )
                    )

        # Check subprocess shell=True
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            if node.func.value.id == "subprocess":
                for kw in node.keywords:
                    if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        self.issues.append(
                            ASTIssue(
                                line=node.lineno,
                                col=node.col_offset,
                                severity="ERROR",
                                category="Security",
                                message="Subprocess executed with 'shell=True'. Highly susceptible to shell injection vulnerabilities.",
                                code_snippet=self._get_snippet(node.lineno),
                            )
                        )

        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        if node.type is None:
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="WARNING",
                    category="Anti-Pattern",
                    message="Bare 'except:' clause caught. Always catch specific exceptions (e.g., 'except ValueError:').",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )
        elif isinstance(node.type, ast.Name) and node.type.id in ("BaseException", "Exception"):
            # Check if body is just 'pass'
            if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                self.issues.append(
                    ASTIssue(
                        line=node.lineno,
                        col=node.col_offset,
                        severity="WARNING",
                        category="Anti-Pattern",
                        message=f"Silent error suppression: '{node.type.id}' caught with bare 'pass'. Errors are being swallowed.",
                        code_snippet=self._get_snippet(node.lineno),
                    )
                )
        self.generic_visit(node)

    def visit_Global(self, node: ast.Global):
        for name in node.names:
            self.globals_used.append(name)
            self.issues.append(
                ASTIssue(
                    line=node.lineno,
                    col=node.col_offset,
                    severity="WARNING",
                    category="Anti-Pattern",
                    message=f"Use of global variable '{name}'. Relying on global state breaks function purity and thread safety.",
                    code_snippet=self._get_snippet(node.lineno),
                )
            )
        self.generic_visit(node)


def analyze_python_ast(source_code: str) -> ASTAnalysisResult:
    """
    Main entry point for Python AST analysis.
    Validates syntax and extracts AST structural insights.
    """
    if not source_code or not source_code.strip():
        return ASTAnalysisResult(is_valid_syntax=True, total_nodes=0)

    source_lines = source_code.splitlines()

    try:
        tree = ast.parse(source_code)
    except SyntaxError as e:
        error_snippet = None
        if e.lineno and 1 <= e.lineno <= len(source_lines):
            error_snippet = source_lines[e.lineno - 1]

        issue = ASTIssue(
            line=e.lineno or 1,
            col=e.offset or 0,
            severity="ERROR",
            category="Syntax",
            message=f"Syntax Error: {e.msg}",
            code_snippet=error_snippet,
        )
        return ASTAnalysisResult(
            is_valid_syntax=False,
            syntax_error=str(e),
            syntax_error_line=e.lineno,
            syntax_error_col=e.offset,
            issues=[issue],
        )

    visitor = CodeMentorASTVisitor(source_lines)
    visitor.visit(tree)

    metrics = {
        "total_functions": len(visitor.functions),
        "total_classes": len(visitor.classes),
        "total_imports": len(visitor.imports),
        "documented_functions": sum(1 for f in visitor.functions if f.has_docstring),
        "documented_classes": sum(1 for c in visitor.classes if c.has_docstring),
        "recursive_functions": sum(1 for f in visitor.functions if f.is_recursive),
        "ast_nodes": visitor.total_nodes,
    }

    return ASTAnalysisResult(
        is_valid_syntax=True,
        total_nodes=visitor.total_nodes,
        functions=visitor.functions,
        classes=visitor.classes,
        imports=visitor.imports,
        issues=visitor.issues,
        metrics=metrics,
    )
