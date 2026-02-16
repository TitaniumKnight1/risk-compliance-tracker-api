from app.models.enums import ControlType, RiskSeverity, RiskStatus


def test_evidence_flow(client, user_token):
    risk = client.post(
        "/risks",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "title": "Risk Evidence",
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
            "title": "Control E",
            "description": "Desc",
            "control_type": ControlType.PREVENTIVE.value,
        },
    )
    control_id = control.json()["id"]

    evidence = client.post(
        f"/evidence/controls/{control_id}/evidence",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"title": "Evidence 1", "description": "Desc", "url": None},
    )
    assert evidence.status_code == 200

    listed = client.get(
        f"/evidence?control_id={control_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 1


def test_evidence_requires_control_id_for_non_admin(client, user_token):
    response = client.get("/evidence", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 400
