from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(str, Enum):
    SUCCESS = "success"
    NEEDS_REVIEW = "needs_review"


class TaskRequest(BaseModel):
    title: str = Field(..., min_length=4, max_length=120)
    goal: str = Field(..., min_length=6, max_length=300)
    context: dict[str, Any] = Field(default_factory=dict)


class AgentStep(BaseModel):
    agent: str
    output: str
    token_cost: int


class TaskResult(BaseModel):
    task_id: str
    title: str
    goal: str
    status: TaskStatus
    score: float
    duration_ms: int
    token_cost: int
    created_at: datetime
    steps: list[AgentStep]
    memory_writeback: dict[str, Any]
    report_markdown: str


class Metrics(BaseModel):
    total_tasks: int = 0
    success_rate: float = 0.0
    average_duration_ms: float = 0.0
    average_token_cost: float = 0.0
    manual_intervention_rate: float = 0.0

