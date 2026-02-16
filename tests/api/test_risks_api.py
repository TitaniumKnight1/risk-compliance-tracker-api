from app.models.enums import RiskSeverity, RiskStatus


def test_risk_crud_and_filters(client, admin_token, user_token):
    create = client.post(
        "/risks",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Risk API",
            "description": "Desc",
            "severity": RiskSeverity.HIGH.value,
            "status": RiskStatus.OPEN.value,
        },
    )
    assert create.status_code == 200
    risk_id = create.json()["id"]

    list_resp = client.get(
        f"/risks?severity={RiskSeverity.HIGH.value}&status={RiskStatus.OPEN.value}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 1

    get_resp = client.get(
        f"/risks/{risk_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert get_resp.status_code == 200

    patch_resp = client.patch(
        f"/risks/{risk_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": RiskStatus.MITIGATED.value},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["status"] == RiskStatus.MITIGATED.value

    forbidden = client.get(
        f"/risks/{risk_id}",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert forbidden.status_code == 403

    delete_resp = client.delete(
        f"/risks/{risk_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert delete_resp.status_code == 200
