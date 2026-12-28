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
) -> dict:
    """Create a conversation and return its response data."""

    response = client.post(
        CONVERSATIONS_URL,
        json={"title": "Test conversation"},
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


def test_create_message(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        json={"content": "Hello, AlfaGen!"},
        headers=headers,
    )

    assert response.status_code == 201

    data = response.json()
    assert data["content"] == "Hello, AlfaGen!"
    assert data["role"] == "user"
    assert data["conversation_id"] == conversation["id"]
    assert "id" in data
    assert "created_at" in data


def test_create_message_with_metadata(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    metadata = {"source": "test", "priority": 1}

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        json={
            "content": "Message with metadata",
            "metadata": metadata,
        },
        headers=headers,
    )

    assert response.status_code == 201
    assert response.json()["metadata"] == metadata


def test_list_messages(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)
    messages_url = f"{CONVERSATIONS_URL}/{conversation['id']}/messages"

    for content in ("First message", "Second message"):
        response = client.post(
            messages_url,
            json={"content": content},
            headers=headers,
        )
        assert response.status_code == 201

    response = client.get(messages_url, headers=headers)

    assert response.status_code == 200

    data = response.json()
    assert len(data) == 2
    assert [message["content"] for message in data] == [
        "First message",
        "Second message",
    ]


def test_list_messages_returns_empty_list(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_list_messages_supports_pagination(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)
    messages_url = f"{CONVERSATIONS_URL}/{conversation['id']}/messages"

    for index in range(3):
        response = client.post(
            messages_url,
            json={"content": f"Message {index}"},
            headers=headers,
        )
        assert response.status_code == 201

    response = client.get(
        messages_url,
        params={"limit": 2, "offset": 1},
        headers=headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert [message["content"] for message in data] == [
        "Message 1",
        "Message 2",
    ]


def test_list_messages_returns_only_requested_conversation(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation1 = create_conversation(client, headers)
    conversation2 = create_conversation(client, headers)

    for conversation, content in (
        (conversation1, "First conversation message"),
        (conversation2, "Second conversation message"),
    ):
        response = client.post(
            f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
            json={"content": content},
            headers=headers,
        )
        assert response.status_code == 201

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation1['id']}/messages",
        headers=headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["content"] == "First conversation message"


def test_create_message_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)
    conversation = create_conversation(client, owner_headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        json={"content": "Unauthorized message"},
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_list_messages_rejects_another_user(
    client: TestClient,
) -> None:
    owner_headers = create_authenticated_user(client)
    another_user_headers = create_authenticated_user(client)
    conversation = create_conversation(client, owner_headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        headers=another_user_headers,
    )

    assert response.status_code == 404


def test_create_message_rejects_empty_content(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        json={"content": ""},
        headers=headers,
    )

    assert response.status_code == 422


def test_create_message_rejects_unauthenticated_request(
    client: TestClient,
) -> None:
    conversation_headers = create_authenticated_user(client)
    conversation = create_conversation(client, conversation_headers)

    response = client.post(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        json={"content": "Unauthorized message"},
    )

    assert response.status_code == 401


def test_list_messages_rejects_unauthenticated_request(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
    )

    assert response.status_code == 401


def test_list_messages_rejects_invalid_limit(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        params={"limit": 0},
        headers=headers,
    )

    assert response.status_code == 422


def test_list_messages_rejects_negative_offset(
    client: TestClient,
) -> None:
    headers = create_authenticated_user(client)
    conversation = create_conversation(client, headers)

    response = client.get(
        f"{CONVERSATIONS_URL}/{conversation['id']}/messages",
        params={"offset": -1},
        headers=headers,
    )

    assert response.status_code == 422
