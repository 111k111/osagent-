from __future__ import annotations

from app.models import TaskResult


def build_report(result: TaskResult) -> str:
    stage_map = {
        "PlannerAgent": "需求整理",
        "ExecutorAgent": "方案执行",
        "QAAgent": "质量检查",
        "CostGuardAgent": "成本检查",
    }
    step_lines = "\n".join(
        f"- **{stage_map.get(step.agent, step.agent)}**: {step.output} (token={step.token_cost})"
        for step in result.steps
    )
    return (
        f"# 任务报告：{result.title}\n\n"
        f"## 基本信息\n"
        f"- 任务ID: `{result.task_id}`\n"
        f"- 目标: {result.goal}\n"
        f"- 状态: {result.status.value}\n"
        f"- 质量评分: {result.score:.2f}\n"
        f"- 总耗时: {result.duration_ms} ms\n"
        f"- Token估算: {result.token_cost}\n\n"
        f"## 执行过程\n{step_lines}\n\n"
        f"## 记忆写回\n"
        f"- 关键词: {result.memory_writeback.get('keywords', [])}\n"
        f"- 长期记忆条目: {result.memory_writeback.get('long_term_items', 0)}\n"
    )
