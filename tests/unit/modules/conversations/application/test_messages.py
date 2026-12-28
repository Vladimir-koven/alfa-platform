import asyncio
from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.application.create_conversation import (
    CreateConversationUseCase,
)
from alfa_platform.modules.conversations.application.create_message import (
    CreateMessageUseCase,
)
from alfa_platform.modules.conversations.application.list_messages import (
    ListMessagesUseCase,
)
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.message import Message, MessageRole
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
    MessageRepository,
)


class InMemoryConversationRepository(ConversationRepository):
    """In-memory conversation repository for tests."""

    def __init__(self) -> None:
        self.conversations: dict[UUID, Conversation] = {}

    async def create(self, conversation: Conversation) -> Conversation:
        self.conversations[conversation.id] = conversation
        return conversation

    async def get_by_id(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        conversation = self.conversations.get(conversation_id)

        if conversation is None or conversation.user_id != user_id:
            return None

        return conversation

    async def list_by_user(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Conversation]:
        conversations = [
            conversation
            for conversation in self.conversations.values()
            if conversation.user_id == user_id
        ]
        return conversations[offset : offset + limit]

    async def rename_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        title: str,
    ) -> Conversation | None:
        conversation = await self.get_by_id(conversation_id, user_id)

        if conversation is None:
            return None

        conversation.rename(title)
        return conversation

    async def archive_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        conversation = await self.get_by_id(conversation_id, user_id)

        if conversation is None:
            return None

        conversation.archive()
        return conversation

    async def delete_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> bool:
        conversation = await self.get_by_id(conversation_id, user_id)

        if conversation is None:
            return False

        del self.conversations[conversation_id]
        return True


class InMemoryMessageRepository(MessageRepository):
    """In-memory message repository for tests."""

    def __init__(
        self,
        conversation_repository: InMemoryConversationRepository,
    ) -> None:
        self._conversation_repository = conversation_repository
        self.messages: dict[UUID, Message] = {}

    async def create_for_user(
        self,
        message: Message,
        user_id: UUID,
    ) -> Message | None:
        conversation = await self._conversation_repository.get_by_id(
            message.conversation_id,
            user_id,
        )

        if conversation is None:
            return None

        self.messages[message.id] = message
        return message

    async def list_by_conversation_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message] | None:
        conversation = await self._conversation_repository.get_by_id(
            conversation_id,
            user_id,
        )

        if conversation is None:
            return None

        messages = [
            message
            for message in self.messages.values()
            if message.conversation_id == conversation_id
        ]

        return messages[offset : offset + limit]


def create_test_dependencies():
    """Create repositories and use cases for message tests."""

    conversation_repository = InMemoryConversationRepository()
    message_repository = InMemoryMessageRepository(conversation_repository)

    create_conversation_use_case = CreateConversationUseCase(
        conversation_repository,
    )
    create_message_use_case = CreateMessageUseCase(message_repository)
    list_messages_use_case = ListMessagesUseCase(message_repository)

    return (
        conversation_repository,
        message_repository,
        create_conversation_use_case,
        create_message_use_case,
        list_messages_use_case,
    )


def test_create_user_message() -> None:
    (
        _,
        repository,
        create_conversation,
        create_message,
        _,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    message = asyncio.run(
        create_message.execute(
            conversation_id=conversation.id,
            user_id=user_id,
            content="Hello, AlfaGen!",
        )
    )

    assert message.conversation_id == conversation.id
    assert message.role == MessageRole.USER
    assert message.content == "Hello, AlfaGen!"
    assert message.id in repository.messages


def test_create_user_message_with_metadata() -> None:
    (
        _,
        _,
        create_conversation,
        create_message,
        _,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    message = asyncio.run(
        create_message.execute(
            conversation_id=conversation.id,
            user_id=user_id,
            content="Hello!",
            metadata={"source": "web"},
        )
    )

    assert message.metadata == {"source": "web"}


def test_create_message_rejects_empty_content() -> None:
    (
        _,
        repository,
        create_conversation,
        create_message,
        _,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    try:
        asyncio.run(
            create_message.execute(
                conversation_id=conversation.id,
                user_id=user_id,
                content="   ",
            )
        )
    except AppException as exc:
        assert exc.code == "INVALID_MESSAGE_CONTENT"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")

    assert repository.messages == {}


def test_create_message_rejects_content_over_limit() -> None:
    (
        _,
        repository,
        create_conversation,
        create_message,
        _,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    try:
        asyncio.run(
            create_message.execute(
                conversation_id=conversation.id,
                user_id=user_id,
                content="a" * 100_001,
            )
        )
    except AppException as exc:
        assert exc.code == "INVALID_MESSAGE_CONTENT"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")

    assert repository.messages == {}


def test_create_message_rejects_another_user() -> None:
    (
        _,
        repository,
        create_conversation,
        create_message,
        _,
    ) = create_test_dependencies()

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_conversation.execute(owner_id))

    try:
        asyncio.run(
            create_message.execute(
                conversation_id=conversation.id,
                user_id=another_user_id,
                content="Unauthorized message",
            )
        )
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")

    assert repository.messages == {}


def test_list_messages_returns_conversation_messages() -> None:
    (
        _,
        _,
        create_conversation,
        create_message,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    asyncio.run(
        create_message.execute(
            conversation.id,
            user_id,
            "First message",
        )
    )
    asyncio.run(
        create_message.execute(
            conversation.id,
            user_id,
            "Second message",
        )
    )

    messages = asyncio.run(list_messages.execute(conversation.id, user_id))

    assert len(messages) == 2
    assert messages[0].content == "First message"
    assert messages[1].content == "Second message"


def test_list_messages_returns_only_requested_conversation() -> None:
    (
        _,
        _,
        create_conversation,
        create_message,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    first_conversation = asyncio.run(create_conversation.execute(user_id))
    second_conversation = asyncio.run(create_conversation.execute(user_id))

    asyncio.run(
        create_message.execute(
            first_conversation.id,
            user_id,
            "First conversation",
        )
    )
    asyncio.run(
        create_message.execute(
            second_conversation.id,
            user_id,
            "Second conversation",
        )
    )

    messages = asyncio.run(list_messages.execute(first_conversation.id, user_id))

    assert len(messages) == 1
    assert messages[0].content == "First conversation"


def test_list_messages_returns_empty_list_for_empty_conversation() -> None:
    (
        _,
        _,
        create_conversation,
        _,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    messages = asyncio.run(list_messages.execute(conversation.id, user_id))

    assert messages == []


def test_list_messages_rejects_another_user() -> None:
    (
        _,
        _,
        create_conversation,
        _,
        list_messages,
    ) = create_test_dependencies()

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_conversation.execute(owner_id))

    try:
        asyncio.run(list_messages.execute(conversation.id, another_user_id))
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")


def test_list_messages_supports_pagination() -> None:
    (
        _,
        _,
        create_conversation,
        create_message,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    for index in range(5):
        asyncio.run(
            create_message.execute(
                conversation.id,
                user_id,
                f"Message {index}",
            )
        )

    messages = asyncio.run(
        list_messages.execute(
            conversation.id,
            user_id,
            limit=2,
            offset=2,
        )
    )

    assert len(messages) == 2
    assert messages[0].content == "Message 2"
    assert messages[1].content == "Message 3"


def test_list_messages_rejects_invalid_limit() -> None:
    (
        _,
        _,
        create_conversation,
        _,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    try:
        asyncio.run(
            list_messages.execute(
                conversation.id,
                user_id,
                limit=101,
            )
        )
    except AppException as exc:
        assert exc.code == "INVALID_PAGINATION"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")


def test_list_messages_rejects_negative_offset() -> None:
    (
        _,
        _,
        create_conversation,
        _,
        list_messages,
    ) = create_test_dependencies()

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_conversation.execute(user_id))

    try:
        asyncio.run(
            list_messages.execute(
                conversation.id,
                user_id,
                offset=-1,
            )
        )
    except AppException as exc:
        assert exc.code == "INVALID_PAGINATION"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")
