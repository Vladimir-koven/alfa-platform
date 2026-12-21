import asyncio
from uuid import UUID

from alfa_platform.modules.conversations.application.create_conversation import (
    CreateConversationUseCase,
)
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class InMemoryConversationRepository(ConversationRepository):
    """In-memory implementation for testing."""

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

    async def update(self, conversation: Conversation) -> Conversation:
        self.conversations[conversation.id] = conversation
        return conversation

    async def delete(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> None:
        conversation = await self.get_by_id(conversation_id, user_id)

        if conversation is not None:
            del self.conversations[conversation_id]


def test_create_conversation_without_title() -> None:
    repository = InMemoryConversationRepository()
    use_case = CreateConversationUseCase(repository)
    user_id = UUID("12345678-1234-5678-1234-567812345678")

    conversation = asyncio.run(use_case.execute(user_id))

    assert conversation.user_id == user_id
    assert conversation.title is None
    assert conversation.id in repository.conversations


def test_create_conversation_with_title() -> None:
    repository = InMemoryConversationRepository()
    use_case = CreateConversationUseCase(repository)
    user_id = UUID("12345678-1234-5678-1234-567812345678")

    conversation = asyncio.run(
        use_case.execute(user_id, title="  My first conversation  ")
    )

    assert conversation.title == "My first conversation"
    assert conversation.id in repository.conversations


def test_create_conversation_rejects_empty_title() -> None:
    repository = InMemoryConversationRepository()
    use_case = CreateConversationUseCase(repository)
    user_id = UUID("12345678-1234-5678-1234-567812345678")

    try:
        asyncio.run(use_case.execute(user_id, title="   "))
    except ValueError as exc:
        assert str(exc) == "Conversation title cannot be empty"
    else:
        raise AssertionError("Expected ValueError")

    assert repository.conversations == {}
