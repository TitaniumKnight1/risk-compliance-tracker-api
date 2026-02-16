def test_audit_requires_admin(client, user_token):
    response = client.get("/audit", headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 403


def test_audit_list_after_write(client, admin_token):
    create = client.post(
        "/risks",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "title": "Risk Audit",
            "description": "Desc",
            "severity": "high",
            "status": "open",
        },
    )
    assert create.status_code == 200

    listed = client.get(
        "/audit?entity_type=risk&action=create",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert listed.status_code == 200
    assert len(listed.json()) >= 1
