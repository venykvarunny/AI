"""
Orchestrator — LangGraph state machine to route tasks to appropriate agents.
"""
from __future__ import annotations

from typing import TypedDict, List, Optional

from app.models.schemas import TaskType
from app.agents.code_review import run_code_review_agent
from app.agents.api_doc_generator import run_api_doc_agent
from app.agents.bug_triage import run_bug_triage_agent
from app.memory.store import update_task
from app.tools.repo_ingest import parse_github_repo_ref, build_repo_snapshot

class AgentState(TypedDict):
    task_id: str
    task_type: TaskType
    content: str
    context: Optional[str]
    result: Optional[str]
    steps: List[dict]
    error: Optional[str]

async def run_workflow(task_id: str, task_type: TaskType, content: str, context: Optional[str] = None):
    """
    Fixed internal orchestration:
      Code Review -> API Doc Gen -> Bug Triage

    The UI should only ever request the orchestrated workflow; task_type is accepted
    for compatibility but ignored for execution ordering.
    """
    steps: list[dict] = []
    try:
        effective_input = content
        effective_context = context or ""

        # Repo URL mode: if "Extra Context" contains a GitHub repo URL, ingest a curated snapshot.
        repo_ref = parse_github_repo_ref(effective_context)
        if repo_ref:
            snapshot, fetched_paths = build_repo_snapshot(repo_ref.repo, ref=repo_ref.ref)
            steps.append(
                {
                    "agent": "RepoIngest",
                    "action": "fetch_github_repo_snapshot",
                    "output": f"Repo: {repo_ref.repo} @ {repo_ref.ref}\nFetched: {len(fetched_paths)} files",
                }
            )
            effective_input = (
                snapshot
                + "\n\n=== USER INPUT ===\n"
                + (content or "").strip()
            ).strip()
            effective_context = (effective_context + "\n\n[Repo URL mode enabled]").strip()

        code_review_report, code_steps = await run_code_review_agent(effective_input, effective_context)
        steps += code_steps

        api_context = (effective_context or "").strip()
        api_context = (
            (api_context + "\n\n") if api_context else ""
        ) + "Code Review Output (for context):\n" + code_review_report
        api_doc_report, api_steps = await run_api_doc_agent(effective_input, api_context)
        steps += api_steps

        triage_context = (effective_context or "").strip()
        triage_input = (
            "User Input:\n"
            + effective_input
            + "\n\n---\n\nCode Review Output:\n"
            + code_review_report
            + "\n\n---\n\nAPI Documentation Output:\n"
            + api_doc_report
        )
        bug_triage_report, bug_steps = await run_bug_triage_agent(triage_input, triage_context)
        steps += bug_steps

        final_markdown = (
            "## Final Output\n\n"
            "### Code Review\n\n"
            f"{code_review_report}\n\n"
            "### API Documentation\n\n"
            f"{api_doc_report}\n\n"
            "### Bug Triage\n\n"
            f"{bug_triage_report}\n"
        )

        update_task(task_id, status="completed", result=final_markdown, steps=steps)
        return {
            "task_id": task_id,
            "task_type": TaskType.orchestrated,
            "content": content,
            "context": context,
            "result": final_markdown,
            "steps": steps,
            "error": None,
        }
    except Exception as e:
        update_task(task_id, status="error", error=str(e), steps=steps)
        return {
            "task_id": task_id,
            "task_type": TaskType.orchestrated,
            "content": content,
            "context": context,
            "result": None,
            "steps": steps,
            "error": str(e),
        }
