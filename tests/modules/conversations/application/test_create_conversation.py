import asyncio
from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.application.archive_conversation import (
    ArchiveConversationUseCase,
)
from alfa_platform.modules.conversations.application.create_conversation import (
    CreateConversationUseCase,
)
from alfa_platform.modules.conversations.application.delete_conversation import (
    DeleteConversationUseCase,
)
from alfa_platform.modules.conversations.application.get_conversation import (
    GetConversationUseCase,
)
from alfa_platform.modules.conversations.application.list_conversations import (
    ListConversationsUseCase,
)
from alfa_platform.modules.conversations.application.rename_conversation import (
    RenameConversationUseCase,
)
from alfa_platform.modules.conversations.domain.entities import (
    Conversation,
    ConversationStatus,
)
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class InMemoryConversationRepository(ConversationRepository):
    """In-memory implementation of the conversation repository for tests."""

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
    except AppException as exc:
        assert exc.code == "INVALID_CONVERSATION_TITLE"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")

    assert repository.conversations == {}


def test_get_conversation_by_owner() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    get_use_case = GetConversationUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_use_case.execute(user_id))

    result = asyncio.run(get_use_case.execute(conversation.id, user_id))

    assert result.id == conversation.id
    assert result.user_id == user_id


def test_get_conversation_rejects_another_user() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    get_use_case = GetConversationUseCase(repository)

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_use_case.execute(owner_id))

    try:
        asyncio.run(get_use_case.execute(conversation.id, another_user_id))
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")


def test_list_conversations_returns_only_user_conversations() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    list_use_case = ListConversationsUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    asyncio.run(create_use_case.execute(user_id))
    asyncio.run(create_use_case.execute(user_id))
    asyncio.run(create_use_case.execute(another_user_id))

    result = asyncio.run(list_use_case.execute(user_id))

    assert len(result) == 2
    assert all(conversation.user_id == user_id for conversation in result)


def test_list_conversations_supports_pagination() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    list_use_case = ListConversationsUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")

    for _ in range(5):
        asyncio.run(create_use_case.execute(user_id))

    result = asyncio.run(list_use_case.execute(user_id, limit=2, offset=2))

    assert len(result) == 2


def test_list_conversations_rejects_invalid_limit() -> None:
    repository = InMemoryConversationRepository()
    use_case = ListConversationsUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")

    try:
        asyncio.run(use_case.execute(user_id, limit=101))
    except AppException as exc:
        assert exc.code == "INVALID_PAGINATION_LIMIT"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")


def test_list_conversations_rejects_negative_offset() -> None:
    repository = InMemoryConversationRepository()
    use_case = ListConversationsUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")

    try:
        asyncio.run(use_case.execute(user_id, offset=-1))
    except AppException as exc:
        assert exc.code == "INVALID_PAGINATION_OFFSET"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")


def test_archive_conversation() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    archive_use_case = ArchiveConversationUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_use_case.execute(user_id))

    archived = asyncio.run(archive_use_case.execute(conversation.id, user_id))

    assert archived.status == ConversationStatus.ARCHIVED
    assert archived.updated_at >= archived.created_at


def test_archive_conversation_rejects_another_user() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    archive_use_case = ArchiveConversationUseCase(repository)

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_use_case.execute(owner_id))

    try:
        asyncio.run(archive_use_case.execute(conversation.id, another_user_id))
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")


def test_rename_conversation() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    rename_use_case = RenameConversationUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_use_case.execute(user_id))

    renamed = asyncio.run(
        rename_use_case.execute(
            conversation_id=conversation.id,
            user_id=user_id,
            title="  Financial Analysis  ",
        )
    )

    assert renamed.title == "Financial Analysis"


def test_rename_conversation_rejects_empty_title() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    rename_use_case = RenameConversationUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_use_case.execute(user_id))

    try:
        asyncio.run(
            rename_use_case.execute(
                conversation_id=conversation.id,
                user_id=user_id,
                title="   ",
            )
        )
    except AppException as exc:
        assert exc.code == "INVALID_CONVERSATION_TITLE"
        assert exc.status_code == 422
    else:
        raise AssertionError("Expected AppException")


def test_rename_conversation_rejects_another_user() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    rename_use_case = RenameConversationUseCase(repository)

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_use_case.execute(owner_id))

    try:
        asyncio.run(
            rename_use_case.execute(
                conversation_id=conversation.id,
                user_id=another_user_id,
                title="Unauthorized rename",
            )
        )
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")


def test_delete_conversation() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    delete_use_case = DeleteConversationUseCase(repository)

    user_id = UUID("12345678-1234-5678-1234-567812345678")
    conversation = asyncio.run(create_use_case.execute(user_id))

    asyncio.run(delete_use_case.execute(conversation.id, user_id))

    assert conversation.id not in repository.conversations


def test_delete_conversation_rejects_another_user() -> None:
    repository = InMemoryConversationRepository()
    create_use_case = CreateConversationUseCase(repository)
    delete_use_case = DeleteConversationUseCase(repository)

    owner_id = UUID("12345678-1234-5678-1234-567812345678")
    another_user_id = UUID("87654321-4321-8765-4321-876543218765")

    conversation = asyncio.run(create_use_case.execute(owner_id))

    try:
        asyncio.run(delete_use_case.execute(conversation.id, another_user_id))
    except AppException as exc:
        assert exc.code == "CONVERSATION_NOT_FOUND"
        assert exc.status_code == 404
    else:
        raise AssertionError("Expected AppException")
