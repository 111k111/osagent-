from __future__ import annotations

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse

from app import db
from app.models import Metrics, TaskRequest, TaskResult
from app.orchestrator import Orchestrator

app = FastAPI(title="Task Operations API", version="2.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
orchestrator = Orchestrator()
db.init_db()


@app.get("/")
def health() -> dict[str, object]:
    return {
        "service": "osagent-api",
        "status": "ok",
        "total_tasks": orchestrator.get_metrics().total_tasks,
    }


@app.post("/api/tasks", response_model=TaskResult)
def create_task(request: TaskRequest) -> TaskResult:
    return orchestrator.run_task(request)


@app.get("/api/tasks", response_model=list[TaskResult])
def list_tasks(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    status: Optional[str] = Query(default=None),
    keyword: Optional[str] = Query(default=None, min_length=1, max_length=100),
) -> list[TaskResult]:
    return orchestrator.list_tasks(limit=limit, offset=offset, status=status, keyword=keyword)


@app.get("/api/tasks/{task_id}", response_model=TaskResult)
def get_task(task_id: str) -> TaskResult:
    result = orchestrator.get_task(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="Task not found")
    return result


@app.get("/api/metrics", response_model=Metrics)
def get_metrics() -> Metrics:
    return orchestrator.get_metrics()


@app.get("/api/tasks/{task_id}/report")
def get_task_report(task_id: str) -> dict[str, str]:
    result = orchestrator.get_task(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"task_id": task_id, "report_markdown": result.report_markdown}


@app.get("/api/tasks/{task_id}/report.md", response_class=PlainTextResponse)
def download_task_report(task_id: str) -> str:
    result = orchestrator.get_task(task_id)
    if not result:
        raise HTTPException(status_code=404, detail="Task not found")
    return result.report_markdown

