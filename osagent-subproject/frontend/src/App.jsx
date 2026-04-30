import { useEffect, useState } from "react";
import { createTask, fetchMetrics, fetchReport, fetchTasks, reportDownloadUrl } from "./api";

const defaultForm = {
  title: "工单分流与响应效率优化",
  goal: "为客服中心设计工单分类、应答与升级处理流程，并生成运营报告",
  department: "客服中心",
  priority: "high",
};

export default function App() {
  const [form, setForm] = useState(defaultForm);
  const [tasks, setTasks] = useState([]);
  const [metrics, setMetrics] = useState(null);
  const [selectedReport, setSelectedReport] = useState("");
  const [selectedTaskId, setSelectedTaskId] = useState("");
  const [filters, setFilters] = useState({ status: "", keyword: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadData(query = filters) {
    const [taskList, metricData] = await Promise.all([
      fetchTasks({ limit: 100, status: query.status, keyword: query.keyword }),
      fetchMetrics(),
    ]);
    setTasks(taskList);
    setMetrics(metricData);
  }

  useEffect(() => {
    loadData().catch((e) => setError(e.message));
  }, []);

  async function onSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await createTask({
        title: form.title,
        goal: form.goal,
        context: { department: form.department, priority: form.priority },
      });
      await loadData();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function openReport(taskId) {
    setError("");
    try {
      const data = await fetchReport(taskId);
      setSelectedTaskId(taskId);
      setSelectedReport(data.report_markdown);
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="page">
      <h1>任务运营控制台</h1>

      <section className="card">
        <h2>创建任务</h2>
        <form onSubmit={onSubmit} className="grid">
          <input
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            placeholder="任务标题"
          />
          <textarea
            value={form.goal}
            onChange={(e) => setForm({ ...form, goal: e.target.value })}
            placeholder="任务目标"
            rows={4}
          />
          <input
            value={form.department}
            onChange={(e) => setForm({ ...form, department: e.target.value })}
            placeholder="部门"
          />
          <input
            value={form.priority}
            onChange={(e) => setForm({ ...form, priority: e.target.value })}
            placeholder="优先级"
          />
          <button disabled={loading}>{loading ? "处理中..." : "创建任务"}</button>
        </form>
      </section>

      <section className="card">
        <h2>运营指标</h2>
        <pre>{metrics ? JSON.stringify(metrics, null, 2) : "暂无数据"}</pre>
      </section>

      <section className="card">
        <h2>任务列表</h2>
        <div className="toolbar">
          <select
            value={filters.status}
            onChange={(e) => setFilters({ ...filters, status: e.target.value })}
          >
            <option value="">全部状态</option>
            <option value="success">success</option>
            <option value="needs_review">needs_review</option>
          </select>
          <input
            value={filters.keyword}
            onChange={(e) => setFilters({ ...filters, keyword: e.target.value })}
            placeholder="按标题或目标搜索"
          />
          <button onClick={() => loadData(filters)}>应用筛选</button>
          <button onClick={() => loadData()}>刷新</button>
        </div>
        <div className="task-list">
          {tasks.map((task) => (
            <div className="task-item" key={task.task_id}>
              <div>
                <strong>{task.title}</strong>
                <p>{task.goal}</p>
                <p>
                  状态: {task.status} | 评分: {task.score} | Token: {task.token_cost}
                </p>
              </div>
              <button onClick={() => openReport(task.task_id)}>查看报告</button>
            </div>
          ))}
          {tasks.length === 0 && <p>暂无任务</p>}
        </div>
      </section>

      <section className="card">
        <h2>任务报告</h2>
        {selectedTaskId && (
          <a href={reportDownloadUrl(selectedTaskId)} target="_blank" rel="noreferrer">
            下载 Markdown 报告
          </a>
        )}
        <pre>{selectedReport || "点击任务“查看报告”后展示"}</pre>
      </section>

      {error && <p className="error">{error}</p>}
    </div>
  );
}
