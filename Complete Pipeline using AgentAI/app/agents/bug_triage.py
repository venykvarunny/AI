"""
Bug Triage Agent — analyzes bug reports and suggests fixes.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from app.tools.code_tools import search_code_patterns
from app.tools.llm_factory import get_llm
from app.memory.store import store_memory, recall_memory

SYSTEM_PROMPT = """You are an expert Bug Triage Agent. Your job is to:
1. Analyze stack traces, error messages, and bug descriptions.
2. Determine the severity (P0, P1, P2, P3) and priority.
3. Identify the likely root cause in the code.
4. Suggest a concrete fix or mitigation strategy.
5. Search for similar past bugs to provide context.

Structure your response with:
## 🚨 Severity Assessment
## 🔍 Root Cause Analysis
## 🛠️ Suggested Fix
## 📚 Similar Past Issues
"""

@tool
def tool_analyze_error(error_text: str) -> str:
    """Analyze error text for common patterns (NullPointer, SyntaxError, etc.)"""
    patterns = [
        r"Traceback",
        r"NullPointerException",
        r"KeyError",
        r"AttributeError",
        r"404 Not Found",
        r"500 Internal Server Error",
        r"ConnectionTimeout",
        r"PermissionError"
    ]
    matches = search_code_patterns(error_text, patterns)
    if not matches:
        return "No common error patterns detected via static search."
    return "\n".join(f"Matched pattern: {m['pattern']}" for m in matches)

async def run_bug_triage_agent(report: str, context: str = "") -> tuple[str, list[dict]]:
    """
    Run the Bug Triage Agent.
    Returns (triage_report, steps)
    """
    llm = get_llm()
    steps = []

    # Step 1: Static Error Analysis
    error_analysis = tool_analyze_error.invoke({"error_text": report})
    steps.append({"agent": "BugTriageAgent", "action": "analyze_error_patterns", "output": error_analysis})

    # Step 2: Recall similar bugs
    past_bugs = recall_memory("bug_triage", limit=3)
    memory_context = ""
    if past_bugs:
        memory_context = "\n\nSimilar past bug reports:\n" + "\n".join(
            f"- {m['key']}: {m['value']}" for m in past_bugs
        )

    # Step 3: LLM Triage
    user_content = f"""Triage the following bug report:

Report:
{report}

Static Pattern Analysis:
{error_analysis}

Additional Context: {context or 'None'}
{memory_context}

Provide a detailed triage report."""

    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_content)]
    response = await llm.ainvoke(messages)
    final_report = response.content
    steps.append({"agent": "BugTriageAgent", "action": "llm_triage", "output": final_report[:500]})

    # Step 4: Store in memory
    severity = "Unknown"
    if "P0" in final_report: severity = "P0"
    elif "P1" in final_report: severity = "P1"
    
    store_memory("bug_triage", f"bug_severity_{severity}", report[:100])

    return final_report, steps
