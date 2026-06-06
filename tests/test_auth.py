def test_register_and_login(client):
    response = client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "name": "User",
            "password": "super-secret",
            "role": "MARKETING_MANAGER",
        },
    )
    assert response.status_code == 200
    assert response.json()["role"] == "MARKETING_MANAGER"

    login = client.post(
        "/api/auth/login", json={"email": "user@example.com", "password": "super-secret"}
    )
    assert login.status_code == 200
    assert login.json()["access_token"]

