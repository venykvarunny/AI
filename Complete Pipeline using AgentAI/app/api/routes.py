"""
FastAPI Routes for AgentOps Monitor.
"""
from __future__ import annotations

import asyncio
import os
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import TaskRequest, TaskResponse, TaskSummary, TaskType
from app.memory.store import save_task, get_task, list_tasks
from app.agents.orchestrator import run_workflow
from app.tools.llm_factory import get_llm

router = APIRouter()

@router.post("/run", response_model=TaskResponse)
async def run_task(request: TaskRequest, background_tasks: BackgroundTasks):
    """Submit a task to the multi-agent pipeline (fixed orchestration)."""
    task_type = TaskType.orchestrated
    # 1. Save to DB with 'running' status
    save_task(request.task_id, task_type, request.content, request.context)
    
    # 2. Run workflow in background
    background_tasks.add_task(
        run_workflow, 
        request.task_id, 
        task_type,
        request.content, 
        request.context
    )
    
    return TaskResponse(
        task_id=request.task_id,
        task_type=task_type,
        status="running"
    )

@router.get("/tasks", response_model=list[TaskSummary])
async def get_tasks_list():
    """List all tasks and their current status."""
    try:
        tasks = list_tasks()
        summaries = []
        for t in tasks:
            try:
                result = t.get("result")
                preview = None
                if result and isinstance(result, str) and len(result) > 0:
                    preview = result[:100] + "..."
                
                summaries.append(TaskSummary(
                    task_id=t["task_id"],
                    task_type=t["task_type"],
                    status=t["status"],
                    created_at=t["created_at"],
                    preview=preview
                ))
            except Exception as e:
                # Skip problematic tasks but continue with others
                print(f"Error processing task {t.get('task_id', 'unknown')}: {e}")
                continue
        return summaries
    except Exception as e:
        print(f"Error in get_tasks_list: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task_details(task_id: str):
    """Get detailed results for a specific task."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskResponse(**task)

@router.get("/health")
async def health_check():
    return {"status": "healthy"}


@router.get("/debug/llm")
async def debug_llm():
    """
    Debug endpoint to confirm effective LLM settings inside the running API process.
    Does NOT return any secrets.
    """
    llm = get_llm()
    return {
        "LLM_PROVIDER": os.getenv("LLM_PROVIDER"),
        "GROQ_MODEL_env": os.getenv("GROQ_MODEL"),
        "OPENAI_MODEL_env": os.getenv("OPENAI_MODEL"),
        "llm_type": type(llm).__name__,
        "llm_model_name": getattr(llm, "model_name", None),
    }
