from app.models.enums import RiskSeverity, RiskStatus, TaskStatus


def test_tasks_flow(client, user_token):
    risk = client.post(
        "/risks",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Risk Task",
            "description": "Desc",
            "severity": RiskSeverity.HIGH.value,
            "status": RiskStatus.OPEN.value,
        },
    )
    risk_id = risk.json()["id"]

    task = client.post(
        f"/tasks/risks/{risk_id}/tasks",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Task 1",
            "description": "Desc",
            "status": TaskStatus.OPEN.value,
        },
    )
    assert task.status_code == 200
    task_id = task.json()["id"]

    listed = client.get(
        f"/tasks?risk_id={risk_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    updated = client.patch(
        f"/tasks/{task_id}",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"status": TaskStatus.DONE.value},
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == TaskStatus.DONE.value


def test_tasks_requires_risk_id_for_non_admin(client, user_token):
    response = client.get("/tasks", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 400
