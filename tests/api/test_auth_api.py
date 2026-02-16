def test_auth_login_refresh_me(client, regular_user, refresh_token):
    login = client.post(
        "/auth/login",
        data={"username": regular_user.email, "password": "UserPass123!"},
    )
    assert login.status_code == 200
    access = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    assert me.json()["email"] == regular_user.email

    refresh = client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh.status_code == 200
    assert refresh.json()["access_token"]
