"""
API Doc Generator Agent — extracts signatures and generates documentation.
"""
from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool

from app.tools.code_tools import extract_function_signatures, detect_language
from app.tools.github_tools import fetch_github_file, fetch_github_repo_tree
from app.tools.llm_factory import get_llm
from app.memory.store import store_memory

SYSTEM_PROMPT = """You are an expert API Documentation Agent. Your job is to:
1. Extract function/method signatures, parameters, and return types.
2. Parse docstrings to understand purpose and side effects.
3. Generate clean, professional Markdown documentation.
4. Include examples where possible based on the code provided.
5. Create an OpenAPI-style overview if REST endpoints are detected.

Structure your response as a professional Technical Specification document.
"""

@tool
def tool_extract_signatures(source_code: str) -> str:
    """Extract signatures from code. Returns a summary of functions and classes."""
    lang = detect_language(source_code)
    sigs = extract_function_signatures(source_code, lang)
    if not sigs:
        return f"No signatures extracted for language: {lang}"
    
    lines = [f"Extracted {len(sigs)} signatures for {lang}:"]
    for s in sigs:
        params = ", ".join(s['params'])
        lines.append(f"- {s['name']}({params}) -> {s.get('return_type', 'Any')}")
    return "\n".join(lines)

@tool
def tool_list_repo_files(repo: str) -> str:
    """List all files in a GitHub repository to identify entry points."""
    files = fetch_github_repo_tree(repo)
    if not files:
        return f"No files found for repo: {repo}"
    return "\n".join(files[:50]) # Limit to 50 files

async def run_api_doc_agent(code: str, context: str = "") -> tuple[str, list[dict]]:
    """
    Run the API Doc Generator Agent.
    Returns (markdown_doc, steps)
    """
    llm = get_llm()
    steps = []
    
    # Step 1: Detect Language and Extract Signatures
    lang = detect_language(code)
    sigs_summary = tool_extract_signatures.invoke({"source_code": code})
    steps.append({"agent": "ApiDocAgent", "action": "extract_signatures", "output": sigs_summary})

    # Step 2: LLM Documentation Generation
    user_content = f"""Generate documentation for the following {lang} code:

```{lang}
{code}
```

Extracted Signatures:
{sigs_summary}

Additional Context: {context or 'None'}

Provide a comprehensive Markdown API documentation."""

    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_content)]
    response = await llm.ainvoke(messages)
    final_doc = response.content
    steps.append({"agent": "ApiDocAgent", "action": "generate_markdown", "output": final_doc[:500]})

    # Step 3: Store in memory
    store_memory("api_doc", f"{lang}_docs_generated", f"Generated doc for {len(code.splitlines())} lines")

    return final_doc, steps
