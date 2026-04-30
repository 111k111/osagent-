from __future__ import annotations

import math
from dataclasses import dataclass

from app.models import AgentStep


def estimate_token_cost(text: str, factor: float = 1.0) -> int:
    # Lightweight token estimator for demo usage.
    return max(8, math.ceil(len(text) / 3 * factor))


@dataclass
class PlannerAgent:
    name: str = "PlannerAgent"

    def run(self, goal: str, context: dict) -> AgentStep:
        plan = (
            f"目标拆解: 1) 明确范围[{context.get('department', '通用')}], "
            "2) 设计执行步骤, 3) 定义验收标准与运营指标。"
        )
        return AgentStep(agent=self.name, output=plan, token_cost=estimate_token_cost(plan, 1.1))


@dataclass
class ExecutorAgent:
    name: str = "ExecutorAgent"

    def run(self, goal: str, plan: str, memory_hits: list[str]) -> AgentStep:
        memory_tip = "；历史经验: " + " | ".join(memory_hits) if memory_hits else "；历史经验: 无"
        output = f"执行方案: 围绕“{goal}”生成实施路径，依据计划[{plan}]进行落地{memory_tip}。"
        return AgentStep(agent=self.name, output=output, token_cost=estimate_token_cost(output, 1.3))


@dataclass
class QAAgent:
    name: str = "QAAgent"

    def run(self, execution_output: str) -> tuple[AgentStep, float]:
        score = 0.9 if "实施路径" in execution_output else 0.65
        output = f"质检完成: 一致性与可执行性评分={score:.2f}。"
        return AgentStep(agent=self.name, output=output, token_cost=estimate_token_cost(output, 0.9)), score


@dataclass
class CostGuardAgent:
    name: str = "CostGuardAgent"

    def run(self, token_cost: int) -> AgentStep:
        advice = "成本健康" if token_cost < 380 else "建议压缩上下文并启用摘要记忆"
        output = f"成本评估: 估算Token={token_cost}，结论={advice}。"
        return AgentStep(agent=self.name, output=output, token_cost=estimate_token_cost(output, 0.8))

