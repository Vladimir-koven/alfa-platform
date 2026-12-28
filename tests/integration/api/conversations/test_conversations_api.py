from uuid import uuid4

from fastapi.testclient import TestClient

AUTH_URL = "/api/v1/auth"
CONVERSATIONS_URL = "/api/v1/conversations"


def create_authenticated_user(client: TestClient) -> dict[str, str]:
    """Register a user and return authentication headers."""

    email = f"user-{uuid4().hex}@example.com"
    password = "StrongPassword123!"

    register_response = client.post(
        f"{AUTH_URL}/register",
        json={
            "email": email,
            "password": password,
        },
    )
    assert register_response.status_code == 201

    login_response = client.post(
        f"{AUTH_URL}/login",
        json={
            "email": email,
            "password": password,
        },
    )
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_conversation(
    client: TestClient,
    headers: dict[str, str],
    title: str = "Test conversation",
) -> dict:
    """Create a conversation and return its response data."""

    response = client.post(
        CONVERSATIONS_URL,
        json={"title": title},
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


def test_create_conversation(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)

    response = client.post(
        CONVERSATIONS_URL,
        json={"title": "My first conversation"},
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()
    assert data["title"] == "My first conversation"
    assert data["status"] == "active"
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_conversation_without_title(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)

    response = client.post(
        CONVERSATIONS_URL,
        json={},
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json()["title"] is None


def test_list_conversations_returns_only_user_conversations(
    client: TestClient,
) -> None:
    headers1 = create_authenticated_user(client)
    headers2 = create_authenticated_user(client)

    create_conversation(client, headers1, "User 1 conversation")
    create_conversation(client, headers2, "User 2 conversation")

    response = client.get(
        CONVERSATIONS_URL,
        headers=headers1,
    )

    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "User 1 conversation"


def test_list_conversations_supports_pagination(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)

    for index in range(3):
        create_conversation(client, headers, f"Conversation {index}")

    response = client.get(
        CONVERSATIONS_URL,
        params={"limit": 2, "offset": 0},
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_conversation_by_owner(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == conversation["id"]


def test_get_conversation_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)

    conversation = create_conversation(client, owner_headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_rename_conversation(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.patch(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        json={"title": "Updated title"},
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated title"


def test_rename_conversation_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)

    conversation = create_conversation(client, owner_headers)

    response = client.patch(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        json={"title": "Unauthorized title"},
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_archive_conversation(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/archive",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "archived"


def test_archive_conversation_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)

    conversation = create_conversation(client, owner_headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/archive",
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_delete_conversation(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.delete(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_delete_conversation_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)

    conversation = create_conversation(client, owner_headers)

    response = client.delete(
        f"{CONVERSATIONS_URL}/{conversation['id']}",
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_list_conversations_rejects_unauthenticated_request(
    client: TestClient,
) -> None:
    response = client.get(CONVERSATIONS_URL)

    assert response.status_code == 401


def test_create_conversation_rejects_unauthenticated_request(
    client: TestClient,
) -> None:
    response = client.post(
        CONVERSATIONS_URL,
        json={"title": "Unauthorized conversation"},
    )

    assert response.status_code == 401
