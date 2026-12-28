def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_register_login_and_me(client):
    register = client.post(
        "/auth/register",
        json={"email": "mahdieh@example.com", "password": "strong-password"},
    )
    assert register.status_code == 201
    assert register.json()["email"] == "mahdieh@example.com"

    duplicate = client.post(
        "/auth/register",
        json={"email": "mahdieh@example.com", "password": "strong-password"},
    )
    assert duplicate.status_code == 409

    login = client.post(
        "/auth/login",
        data={"username": "mahdieh@example.com", "password": "strong-password"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "mahdieh@example.com"


def test_login_rejects_wrong_password(client):
    client.post(
        "/auth/register",
        json={"email": "reader@example.com", "password": "strong-password"},
    )
    response = client.post(
        "/auth/login",
        data={"username": "reader@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_me_requires_auth(client):
    assert client.get("/auth/me").status_code == 401
