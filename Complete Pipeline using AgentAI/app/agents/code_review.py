"""
Code Review Agent — analyzes code for bugs, security issues, and style.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from app.tools.code_tools import analyze_python_code, detect_language, search_code_patterns
from app.tools.github_tools import fetch_github_file
from app.tools.llm_factory import get_llm
from app.memory.store import store_memory, recall_memory


SYSTEM_PROMPT = """You are an expert Code Review Agent. Your job is to:
1. Identify bugs, logic errors, and potential exceptions
2. Flag security vulnerabilities (injection, hardcoded secrets, unsafe eval, etc.)
3. Assess code quality: naming conventions, DRY violations, complexity
4. Suggest concrete improvements with code examples where helpful
5. Score the code from 0-100 and provide a severity breakdown

Always structure your response with these sections:
## 📋 Summary
## 🐛 Bugs & Logic Errors
## 🔒 Security Issues
## 🧹 Code Quality
## ✅ Recommendations
## 🏆 Score: X/100
"""


@tool
def tool_analyze_code(source_code: str) -> str:
    """Statically analyze Python code using AST. Returns metrics and issues."""
    result = analyze_python_code(source_code)
    lines = [
        f"Language: Python",
        f"Lines: {result['line_count']}",
        f"Functions: {len(result['functions'])}",
        f"Classes: {len(result['classes'])}",
        f"Imports: {', '.join(result['imports'][:10])}",
        f"Static Issues Found: {len(result['issues'])}",
        "",
        "--- Static Issues ---",
    ]
    for issue in result["issues"]:
        lines.append(f"  • {issue}")
    lines.append(f"\nBase Complexity Score: {result['complexity_score']}/100")
    return "\n".join(lines)


@tool
def tool_fetch_github_file(repo_and_path: str) -> str:
    """Fetch a file from GitHub. Format: 'owner/repo::path/to/file.py'"""
    if "::" not in repo_and_path:
        return "[ERROR] Expected format: 'owner/repo::path/to/file'"
    repo, path = repo_and_path.split("::", 1)
    return fetch_github_file(repo.strip(), path.strip())


@tool
def tool_search_security_patterns(source_code: str) -> str:
    """Search for common security anti-patterns in any language."""
    patterns = [
        r"eval\s*\(",
        r"exec\s*\(",
        r"shell\s*=\s*True",
        r"password\s*=\s*['\"][^'\"]+['\"]",
        r"secret\s*=\s*['\"][^'\"]+['\"]",
        r"api_key\s*=\s*['\"][^'\"]+['\"]",
        r"token\s*=\s*['\"][^'\"]+['\"]",
        r"SELECT .* FROM .* WHERE",  # potential SQL injection
        r"os\.system\s*\(",
        r"subprocess.*shell.*true",
    ]
    matches = search_code_patterns(source_code, patterns)
    if not matches:
        return "✅ No obvious security anti-patterns detected."
    return "\n".join(
        f"Line {m['line']}: [{m['pattern']}] → {m['content']}" for m in matches
    )


async def run_code_review_agent(code: str, context: str = "") -> tuple[str, list[dict]]:
    """
    Run the Code Review Agent on the provided code.
    Returns (final_report, steps)
    """
    llm = get_llm()
    steps = []

    # Step 1: Static analysis
    lang = detect_language(code)
    steps.append({"agent": "CodeReviewAgent", "action": "detect_language", "output": f"Detected: {lang}"})

    static_report = ""
    if lang == "python":
        static_report = tool_analyze_code.invoke({"source_code": code})
        steps.append({"agent": "CodeReviewAgent", "action": "static_analysis", "output": static_report[:500]})

    # Step 2: Security scan
    sec_report = tool_search_security_patterns.invoke({"source_code": code})
    steps.append({"agent": "CodeReviewAgent", "action": "security_scan", "output": sec_report[:500]})

    # Step 3: Recall past issues of the same type for context
    past_memory = recall_memory("code_review", limit=3)
    memory_context = ""
    if past_memory:
        memory_context = "\n\nPrevious review patterns to consider:\n" + "\n".join(
            f"- {m['key']}: {m['value']}" for m in past_memory
        )

    # Step 4: LLM deep review
    user_content = f"""Review the following {lang} code:

```{lang}
{code}
```

Static Analysis Results:
{static_report}

Security Scan Results:
{sec_report}

Additional Context: {context or 'None'}
{memory_context}

Provide a thorough code review following the required structure."""

    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_content)]
    response = await llm.ainvoke(messages)
    final_report = response.content
    steps.append({"agent": "CodeReviewAgent", "action": "llm_review", "output": final_report[:500]})

    # Step 5: Store key issues in memory
    if "SECURITY" in final_report or "security" in final_report.lower():
        store_memory("code_review", "security_issue_detected", f"Security issues found in {lang} code")
    store_memory("code_review", f"{lang}_reviewed", f"Lines: {len(code.splitlines())}")

    return final_report, steps
