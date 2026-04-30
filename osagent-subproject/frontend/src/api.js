const API_BASE = "http://127.0.0.1:8000";

async function request(path, options) {
  const res = await fetch(`${API_BASE}${path}`, options);
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "请求失败");
  }
  return res.json();
}

export function createTask(payload) {
  return request("/api/tasks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export function fetchTasks(params = {}) {
  const qs = new URLSearchParams();
  if (params.limit) qs.set("limit", String(params.limit));
  if (params.offset) qs.set("offset", String(params.offset));
  if (params.status) qs.set("status", params.status);
  if (params.keyword) qs.set("keyword", params.keyword);
  const query = qs.toString();
  return request(`/api/tasks${query ? `?${query}` : ""}`);
}

export function fetchMetrics() {
  return request("/api/metrics");
}

export function fetchReport(taskId) {
  return request(`/api/tasks/${taskId}/report`);
}

export function reportDownloadUrl(taskId) {
  return `${API_BASE}/api/tasks/${taskId}/report.md`;
}
