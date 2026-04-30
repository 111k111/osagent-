from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from app.models import AgentStep, TaskResult, TaskStatus

DB_PATH = Path("data/osagent.db")


def get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                task_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                goal TEXT NOT NULL,
                status TEXT NOT NULL,
                score REAL NOT NULL,
                duration_ms INTEGER NOT NULL,
                token_cost INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                steps_json TEXT NOT NULL,
                memory_writeback_json TEXT NOT NULL,
                report_markdown TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_task(result: TaskResult) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO tasks
            (task_id, title, goal, status, score, duration_ms, token_cost, created_at, steps_json, memory_writeback_json, report_markdown)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.task_id,
                result.title,
                result.goal,
                result.status.value,
                result.score,
                result.duration_ms,
                result.token_cost,
                result.created_at.isoformat(),
                json.dumps([step.model_dump() for step in result.steps], ensure_ascii=False),
                json.dumps(result.memory_writeback, ensure_ascii=False),
                result.report_markdown,
            ),
        )
        conn.commit()


def list_tasks(
    *,
    limit: int = 50,
    offset: int = 0,
    status: str | None = None,
    keyword: str | None = None,
) -> list[TaskResult]:
    with get_conn() as conn:
        query = "SELECT * FROM tasks"
        params: list[object] = []
        clauses: list[str] = []
        if status:
            clauses.append("status = ?")
            params.append(status)
        if keyword:
            clauses.append("(title LIKE ? OR goal LIKE ?)")
            params.extend([f"%{keyword}%", f"%{keyword}%"])
        if clauses:
            query += " WHERE " + " AND ".join(clauses)
        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        rows = conn.execute(query, params).fetchall()
    return [_row_to_task(row) for row in rows]


def get_task(task_id: str) -> TaskResult | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
    return _row_to_task(row) if row else None


def _row_to_task(row: sqlite3.Row) -> TaskResult:
    from datetime import datetime

    steps_data = json.loads(row["steps_json"])
    return TaskResult(
        task_id=row["task_id"],
        title=row["title"],
        goal=row["goal"],
        status=TaskStatus(row["status"]),
        score=row["score"],
        duration_ms=row["duration_ms"],
        token_cost=row["token_cost"],
        created_at=datetime.fromisoformat(row["created_at"]),
        steps=[AgentStep(**item) for item in steps_data],
        memory_writeback=json.loads(row["memory_writeback_json"]),
        report_markdown=row["report_markdown"],
    )
