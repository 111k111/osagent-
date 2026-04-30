# OSAgent Multi-Agent Fullstack

基于 `XA-202612` 升级后的完整子项目：

- API 后端（FastAPI）
- React 前端（Vite）
- SQLite 数据库持久化
- 多 Agent 协同流程
- 任务报告自动生成

## 功能清单

- **多Agent协同**：`Planner -> Executor -> QA -> CostGuard`
- **双层记忆**：短期会话记忆 + 长期经验记忆
- **数据库存储**：任务、步骤、评分、报告落库（`data/osagent.db`）
- **报告生成**：每个任务自动生成 Markdown 报告
- **运营指标**：成功率、平均时延、平均 Token、人工介入率

## 项目结构

```text
osagent-subproject/
  app/                  # FastAPI 后端
  frontend/             # React 前端
  data/                 # SQLite 文件目录（自动创建）
  tests/
  requirements.txt
```

## 后端启动

```bash
cd osagent-subproject
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

也可以直接双击：`start-backend.bat`
并发压测可用：`start-backend-loadtest.bat`（多 worker，无热重载）

后端地址：

- API: <http://127.0.0.1:8000>
- Swagger: <http://127.0.0.1:8000/docs>

## 前端启动

```bash
cd osagent-subproject/frontend
npm install
npm run dev
```

也可以直接双击：`start-frontend.bat`
端口检查可用：`check-ports.bat`

前端地址：

- <http://127.0.0.1:5173>

## 核心 API

- `POST /api/tasks`：创建任务并执行多 Agent，返回任务结果与报告
- `GET /api/tasks`：任务列表（支持 `limit/offset/status/keyword`）
- `GET /api/tasks/{task_id}`：任务详情
- `GET /api/tasks/{task_id}/report`：获取报告
- `GET /api/tasks/{task_id}/report.md`：导出 Markdown 报告
- `GET /api/metrics`：运营指标

## 创建任务示例

```json
{
  "title": "智能工单分流",
  "goal": "为客服中心设计多Agent协同的工单分类、应答与升级处理流程",
  "context": {
    "department": "客服中心",
    "priority": "high"
  }
}
```

## 测试

```bash
pytest -q
```

