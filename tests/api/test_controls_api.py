from app.models.enums import ControlType, RiskSeverity, RiskStatus


def test_controls_flow(client, regular_user, user_token):
    risk = client.post(
        "/risks",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Risk Control",
            "description": "Desc",
            "severity": RiskSeverity.MEDIUM.value,
            "status": RiskStatus.OPEN.value,
        },
    )
    risk_id = risk.json()["id"]

    control = client.post(
        f"/controls/risks/{risk_id}/controls",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Control 1",
            "description": "Desc",
            "control_type": ControlType.DETECTIVE.value,
        },
    )
    assert control.status_code == 200
    control_id = control.json()["id"]

    listed = client.get(
        f"/controls?risk_id={risk_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    updated = client.patch(
        f"/controls/{control_id}",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"title": "Control 2"},
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Control 2"


def test_controls_requires_risk_id_for_non_admin(client, user_token):
    response = client.get("/controls", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 400
