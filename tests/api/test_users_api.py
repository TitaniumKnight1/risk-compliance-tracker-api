def test_admin_can_create_user(client, admin_token):
    response = client.post(
        "/users",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "email": "new-user@example.com",
            "password": "Password123!",
            "full_name": "New User",
            "role": "user",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == "new-user@example.com"


def test_non_admin_cannot_create_user(client, user_token):
    response = client.post(
        "/users",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "email": "blocked-user@example.com",
            "password": "Password123!",
            "full_name": "Blocked User",
            "role": "user",
        },
    )

    assert response.status_code == 403
