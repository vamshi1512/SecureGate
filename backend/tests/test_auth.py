from __future__ import annotations

from tests.conftest import login_headers


async def test_login_and_me(client):
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": "admin@securegate.dev", "password": "Admin123!"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["user"]["role"] == "admin"

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {payload['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "admin@securegate.dev"


async def test_admin_can_list_seeded_users(client):
    headers = await login_headers(client)

    response = await client.get("/api/v1/auth/users", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 3
    assert any(user["email"] == "analyst@securegate.dev" for user in body["items"])
