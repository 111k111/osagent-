from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_task_and_metrics():
    payload = {
        "title": "运维异常分流任务",
        "goal": "为运维场景设计自动化巡检与异常分流方案",
        "context": {"department": "运维中心"},
    }
    response = client.post("/api/tasks", json=payload)
    assert response.status_code == 200
    result = response.json()
    assert result["task_id"]
    assert result["title"] == "运维异常分流任务"
    assert result["status"] in ("success", "needs_review")
    assert result["token_cost"] > 0
    assert len(result["steps"]) == 4
    assert "# 任务报告" in result["report_markdown"]

    metrics = client.get("/api/metrics")
    assert metrics.status_code == 200
    metric_data = metrics.json()
    assert metric_data["total_tasks"] >= 1

    task_list = client.get("/api/tasks")
    assert task_list.status_code == 200
    assert isinstance(task_list.json(), list)
    filtered = client.get("/api/tasks?status=success")
    assert filtered.status_code == 200

    report = client.get(f"/api/tasks/{result['task_id']}/report")
    assert report.status_code == 200
    assert "report_markdown" in report.json()
    report_md = client.get(f"/api/tasks/{result['task_id']}/report.md")
    assert report_md.status_code == 200
    assert "# 任务报告" in report_md.text


def test_get_nonexistent_task():
    response = client.get("/api/tasks/unknown-id")
    assert response.status_code == 404

