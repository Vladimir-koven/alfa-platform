from uuid import uuid4

from fastapi.testclient import TestClient

AUTH_URL = "/api/v1/auth"


def register_user(client: TestClient) -> tuple[str, str]:
    """Register a user and return email and password."""

    email = f"test-{uuid4().hex}@example.com"
    password = "StrongPassword123!"

    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 201

    return email, password


def test_register_user_returns_created_user(
    client: TestClient,
) -> None:
    email = f"test-{uuid4().hex}@example.com"

    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "email": email,
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 201

    data = response.json()
    assert data["email"] == email
    assert data["is_active"] is True
    assert "id" in data
    assert "created_at" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_register_user_rejects_duplicate_email(
    client: TestClient,
) -> None:
    email, password = register_user(client)

    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 409


def test_register_user_rejects_short_password(
    client: TestClient,
) -> None:
    response = client.post(
        f"{AUTH_URL}/register",
        json={
            "email": f"test-{uuid4().hex}@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422


def test_login_returns_access_token(
    client: TestClient,
) -> None:
    email, password = register_user(client)

    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


def test_login_rejects_invalid_password(
    client: TestClient,
) -> None:
    email, _ = register_user(client)

    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_rejects_unknown_email(
    client: TestClient,
) -> None:
    response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": f"unknown-{uuid4().hex}@example.com",
            "password": "StrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_get_me_rejects_unauthenticated_request(
    client: TestClient,
) -> None:
    response = client.get(f"{AUTH_URL}/me")

    assert response.status_code == 401


def test_get_me_returns_authenticated_user(
    client: TestClient,
) -> None:
    email, password = register_user(client)

    login_response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]

    response = client.get(
        f"{AUTH_URL}/me",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["email"] == email
    assert data["is_active"] is True


def test_get_me_rejects_invalid_token(
    client: TestClient,
) -> None:
    response = client.get(
        f"{AUTH_URL}/me",
        headers={
            "Authorization": "Bearer invalid-token",
        },
    )

    assert response.status_code == 401
