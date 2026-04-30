from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field

from app.agents import CostGuardAgent, ExecutorAgent, PlannerAgent, QAAgent
from app import db
from app.memory import MemoryStore
from app.models import Metrics, TaskRequest, TaskResult, TaskStatus
from app.report import build_report


@dataclass
class Orchestrator:
    memory: MemoryStore = field(default_factory=MemoryStore)
    planner: PlannerAgent = field(default_factory=PlannerAgent)
    executor: ExecutorAgent = field(default_factory=ExecutorAgent)
    qa: QAAgent = field(default_factory=QAAgent)
    cost_guard: CostGuardAgent = field(default_factory=CostGuardAgent)
    def run_task(self, request: TaskRequest) -> TaskResult:
        start = time.perf_counter()
        task_id = str(uuid.uuid4())
        steps = []

        planner_step = self.planner.run(request.goal, request.context)
        steps.append(planner_step)
        self.memory.write_short(task_id, planner_step.output)

        keywords = self._extract_keywords(request.goal)
        memory_hits = self.memory.query_long(keywords=keywords, top_k=3)
        exec_step = self.executor.run(request.goal, planner_step.output, memory_hits)
        steps.append(exec_step)
        self.memory.write_short(task_id, exec_step.output)

        qa_step, score = self.qa.run(exec_step.output)
        steps.append(qa_step)
        self.memory.write_short(task_id, qa_step.output)

        token_cost = sum(step.token_cost for step in steps)
        cost_step = self.cost_guard.run(token_cost)
        steps.append(cost_step)
        token_cost += cost_step.token_cost

        status = TaskStatus.SUCCESS if score >= 0.8 else TaskStatus.NEEDS_REVIEW
        duration_ms = int((time.perf_counter() - start) * 1000)

        for keyword in keywords:
            self.memory.write_long(keyword, f"{request.goal} -> {exec_step.output[:80]}")

        result = TaskResult(
            task_id=task_id,
            title=request.title,
            goal=request.goal,
            status=status,
            score=score,
            duration_ms=duration_ms,
            token_cost=token_cost,
            created_at=self._now(),
            steps=steps,
            memory_writeback={"keywords": keywords, "long_term_items": len(keywords)},
            report_markdown="",
        )
        result.report_markdown = build_report(result)
        db.save_task(result)
        return result

    def get_task(self, task_id: str) -> TaskResult | None:
        return db.get_task(task_id)

    def list_tasks(
        self, *, limit: int = 50, offset: int = 0, status: str | None = None, keyword: str | None = None
    ) -> list[TaskResult]:
        return db.list_tasks(limit=limit, offset=offset, status=status, keyword=keyword)

    def get_metrics(self) -> Metrics:
        results = self.list_tasks()
        if not results:
            return Metrics()
        total = len(results)
        success = sum(1 for r in results if r.status == TaskStatus.SUCCESS)
        needs_review = total - success
        return Metrics(
            total_tasks=total,
            success_rate=round(success / total, 4),
            average_duration_ms=round(sum(r.duration_ms for r in results) / total, 2),
            average_token_cost=round(sum(r.token_cost for r in results) / total, 2),
            manual_intervention_rate=round(needs_review / total, 4),
        )

    @staticmethod
    def _extract_keywords(goal: str) -> list[str]:
        fragments = [x.strip() for x in goal.replace("，", " ").replace(",", " ").split(" ") if x.strip()]
        if not fragments:
            return ["default"]
        return fragments[:3]

    @staticmethod
    def _now():
        from datetime import datetime, timezone

        return datetime.now(tz=timezone.utc)

