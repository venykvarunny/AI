"""
Pydantic schemas for request / response models.
"""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    orchestrated = "orchestrated"
    code_review = "code_review"
    api_doc = "api_doc"
    bug_triage = "bug_triage"


class TaskRequest(BaseModel):
    content: str = Field(..., description="Code snippet, GitHub URL, or bug report text")
    context: Optional[str] = Field(None, description="Extra context / repo URL")
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))


class AgentStep(BaseModel):
    agent: str
    action: str
    output: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class TaskResponse(BaseModel):
    task_id: str
    task_type: TaskType
    status: str  # "running" | "completed" | "error"
    result: Optional[str] = None
    steps: list[AgentStep] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    error: Optional[str] = None


class TaskSummary(BaseModel):
    task_id: str
    task_type: TaskType
    status: str
    created_at: datetime
    preview: Optional[str] = None
