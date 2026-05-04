"""
Tool: Static code analysis helpers (AST-based, language-agnostic patterns).
"""
from __future__ import annotations

import ast
import re
import textwrap
from typing import Any


# ── Python AST Analysis ───────────────────────────────────────────────────────

def analyze_python_code(source: str) -> dict:
    """
    Parse Python source with AST and return structural metrics.
    Returns: {functions, classes, imports, issues, complexity_score}
    """
    issues = []
    functions = []
    classes = []
    imports = []

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return {
            "functions": [],
            "classes": [],
            "imports": [],
            "issues": [f"SyntaxError: {e}"],
            "complexity_score": 0,
            "parse_error": True,
            "line_count": len(source.splitlines()),
        }

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            func_info = {
                "name": node.name,
                "line": node.lineno,
                "args": [a.arg for a in node.args.args],
                "has_docstring": (
                    isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    if node.body else False
                ),
                "is_async": isinstance(node, ast.AsyncFunctionDef),
            }
            functions.append(func_info)

            if not func_info["has_docstring"]:
                issues.append(
                    f"Line {node.lineno}: Function `{node.name}` is missing a docstring."
                )

            # Complexity: count branches
            branches = sum(
                1 for n in ast.walk(node)
                if isinstance(n, (ast.If, ast.For, ast.While, ast.ExceptHandler, ast.With))
            )
            if branches > 10:
                issues.append(
                    f"Line {node.lineno}: Function `{node.name}` has high cyclomatic complexity ({branches})."
                )

        elif isinstance(node, ast.ClassDef):
            classes.append({"name": node.name, "line": node.lineno})

        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            if isinstance(node, ast.ImportFrom):
                imports.append(f"from {node.module} import ...")
            else:
                for alias in node.names:
                    imports.append(f"import {alias.name}")

    # Security pattern checks
    security_patterns = [
        (r"eval\s*\(", "Use of `eval()` is dangerous and may allow code injection."),
        (r"exec\s*\(", "Use of `exec()` is dangerous and may allow code injection."),
        (r"__import__\s*\(", "Dynamic `__import__()` can be a security risk."),
        (r"pickle\.loads?\s*\(", "`pickle.load` can execute arbitrary code — avoid with untrusted data."),
        (r"subprocess\..*shell\s*=\s*True", "shell=True in subprocess is a command injection risk."),
        (r"os\.system\s*\(", "`os.system()` is vulnerable to shell injection — prefer subprocess."),
        (r"password\s*=\s*['\"][^'\"]+['\"]", "Hardcoded password detected!"),
        (r"secret\s*=\s*['\"][^'\"]+['\"]", "Hardcoded secret detected!"),
        (r"api_key\s*=\s*['\"][^'\"]+['\"]", "Hardcoded API key detected!"),
    ]

    for i, line in enumerate(source.splitlines(), 1):
        for pattern, msg in security_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                issues.append(f"Line {i} [SECURITY]: {msg}")

    complexity_score = max(0, 100 - len(issues) * 5)

    return {
        "functions": functions,
        "classes": classes,
        "imports": list(set(imports)),
        "issues": issues,
        "complexity_score": complexity_score,
        "line_count": len(source.splitlines()),
    }


def detect_language(code: str) -> str:
    """Heuristic language detection."""
    code_lower = code.lower()
    if "def " in code and ("import " in code or "class " in code):
        return "python"
    if re.search(r"(public|private|protected)\s+(void|int|string|bool|class)", code):
        return "csharp"
    if re.search(r"(function\s+\w+|const\s+\w+\s*=|let\s+\w+\s*=|=>)", code):
        return "javascript"
    if re.search(r"(public|private)\s+(static|class|void|int|String)", code):
        return "java"
    return "unknown"


def extract_function_signatures(source: str, language: str = "python") -> list[dict]:
    """
    Extract function/method signatures from source code.
    Returns list of {name, params, return_type, docstring, line}
    """
    if language == "python":
        return _extract_python_signatures(source)
    elif language in ("javascript", "typescript"):
        return _extract_js_signatures(source)
    return []


def _extract_python_signatures(source: str) -> list[dict]:
    sigs = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return sigs

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # Get return annotation
            ret = ""
            if node.returns:
                ret = ast.unparse(node.returns) if hasattr(ast, "unparse") else ""

            # Get params with annotations
            params = []
            for arg in node.args.args:
                annotation = ""
                if arg.annotation:
                    annotation = (
                        ast.unparse(arg.annotation) if hasattr(ast, "unparse") else ""
                    )
                params.append(f"{arg.arg}: {annotation}" if annotation else arg.arg)

            # Docstring
            docstring = ""
            if (
                node.body
                and isinstance(node.body[0], ast.Expr)
                and isinstance(node.body[0].value, ast.Constant)
            ):
                docstring = node.body[0].value.value

            sigs.append({
                "name": node.name,
                "params": params,
                "return_type": ret,
                "docstring": docstring,
                "line": node.lineno,
                "is_async": isinstance(node, ast.AsyncFunctionDef),
            })
    return sigs


def _extract_js_signatures(source: str) -> list[dict]:
    """Simple regex-based JS/TS function extraction."""
    sigs = []
    pattern = re.compile(
        r"(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)|"
        r"(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(([^)]*)\)\s*=>"
    )
    for m in pattern.finditer(source):
        name = m.group(1) or m.group(3) or "anonymous"
        params_str = (m.group(2) or m.group(4) or "").strip()
        params = [p.strip() for p in params_str.split(",") if p.strip()]
        line = source[: m.start()].count("\n") + 1
        sigs.append({"name": name, "params": params, "return_type": "", "docstring": "", "line": line, "is_async": "async" in (m.group(0) or "")})
    return sigs


def search_code_patterns(source: str, patterns: list[str]) -> list[dict]:
    """Search for regex patterns in source; return [{line, pattern, match}]."""
    results = []
    lines = source.splitlines()
    for pattern in patterns:
        try:
            rx = re.compile(pattern, re.IGNORECASE)
            for i, line in enumerate(lines, 1):
                if rx.search(line):
                    results.append({"line": i, "pattern": pattern, "content": line.strip()})
        except re.error:
            pass
    return results
