from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from alfa_platform.infrastructure.database.models.conversation import (
    ConversationModel,
)
from alfa_platform.infrastructure.database.models.message import MessageModel
from alfa_platform.infrastructure.database.models.user import UserModel
from alfa_platform.infrastructure.database.session import Database
from alfa_platform.modules.auth.domain.entities import User
from alfa_platform.modules.auth.infrastructure.repositories import (
    SQLAlchemyUserRepository,
)
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.message import MessageRole
from alfa_platform.modules.conversations.infrastructure.repositories import (
    SQLAlchemyConversationRepository,
)


async def create_test_user(session: AsyncSession) -> User:
    repository = SQLAlchemyUserRepository(session)
    user = User(
        email=f"repo-{uuid4().hex}@example.com",
        password_hash="test-password-hash",
    )
    return await repository.create(user)


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def db_session(
    test_settings,
    anyio_backend: str,
) -> AsyncIterator[AsyncSession]:
    """Provide an isolated session for repository tests."""

    database = Database(test_settings)

    async def clear_database(session: AsyncSession) -> None:
        await session.execute(delete(MessageModel))
        await session.execute(delete(ConversationModel))
        await session.execute(delete(UserModel))
        await session.commit()

    try:
        async with database.session_factory() as session:
            await clear_database(session)

            yield session

            await clear_database(session)
    finally:
        await database.dispose()


# ------------------------------------------------------------------
# User repository
# ------------------------------------------------------------------


@pytest.mark.anyio
async def test_user_repository_creates_and_gets_user(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyUserRepository(db_session)

    user = User(
        email=f"user-{uuid4().hex}@example.com",
        password_hash="test-password-hash",
    )

    created_user = await repository.create(user)
    retrieved_user = await repository.get_by_id(user.id)

    assert created_user.id == user.id
    assert created_user.email == user.email
    assert retrieved_user is not None
    assert retrieved_user.id == user.id
    assert retrieved_user.password_hash == "test-password-hash"


@pytest.mark.anyio
async def test_user_repository_gets_user_by_email(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyUserRepository(db_session)

    user = User(
        email=f"user-{uuid4().hex}@example.com",
        password_hash="test-password-hash",
    )

    await repository.create(user)

    retrieved_user = await repository.get_by_email(f"  {user.email.upper()}  ")

    assert retrieved_user is not None
    assert retrieved_user.id == user.id
    assert retrieved_user.email == user.email


@pytest.mark.anyio
async def test_user_repository_returns_none_for_unknown_id(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyUserRepository(db_session)

    result = await repository.get_by_id(uuid4())

    assert result is None


@pytest.mark.anyio
async def test_user_repository_returns_none_for_unknown_email(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyUserRepository(db_session)

    result = await repository.get_by_email(f"unknown-{uuid4().hex}@example.com")

    assert result is None


# ------------------------------------------------------------------
# Conversation repository
# ------------------------------------------------------------------


@pytest.mark.anyio
async def test_conversation_repository_creates_and_gets_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Repository test",
    )

    created = await repository.create(conversation)

    retrieved = await repository.get_by_id(
        conversation.id,
        user.id,
    )

    assert created.id == conversation.id
    assert created.title == "Repository test"
    assert retrieved is not None
    assert retrieved.id == conversation.id
    assert retrieved.user_id == user.id


@pytest.mark.anyio
async def test_conversation_repository_rejects_another_owner(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)
    another_user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Private conversation",
    )

    await repository.create(conversation)

    result = await repository.get_by_id(
        conversation.id,
        another_user.id,
    )

    assert result is None


@pytest.mark.anyio
async def test_conversation_repository_lists_only_user_conversations(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)
    another_user = await create_test_user(db_session)

    for index in range(3):
        await repository.create(
            Conversation(
                user_id=user.id,
                title=f"Conversation {index}",
            )
        )

    await repository.create(
        Conversation(
            user_id=another_user.id,
            title="Another user's conversation",
        )
    )

    result = await repository.list_by_user(user.id)

    assert len(result) == 3
    assert all(item.user_id == user.id for item in result)


@pytest.mark.anyio
async def test_conversation_repository_supports_pagination(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    for index in range(5):
        await repository.create(
            Conversation(
                user_id=user.id,
                title=f"Conversation {index}",
            )
        )

    first_page = await repository.list_by_user(
        user.id,
        limit=2,
        offset=0,
    )
    second_page = await repository.list_by_user(
        user.id,
        limit=2,
        offset=2,
    )

    assert len(first_page) == 2
    assert len(second_page) == 2
    assert {item.id for item in first_page}.isdisjoint(
        {item.id for item in second_page}
    )


@pytest.mark.anyio
async def test_conversation_repository_renames_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Old title",
    )

    await repository.create(conversation)

    result = await repository.rename_for_user(
        conversation.id,
        user.id,
        "New title",
    )

    assert result is not None
    assert result.title == "New title"


@pytest.mark.anyio
async def test_conversation_repository_cannot_rename_another_users_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)
    another_user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Original title",
    )

    await repository.create(conversation)

    result = await repository.rename_for_user(
        conversation.id,
        another_user.id,
        "Unauthorized title",
    )

    assert result is None


@pytest.mark.anyio
async def test_conversation_repository_archives_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Archive test",
    )

    await repository.create(conversation)

    result = await repository.archive_for_user(
        conversation.id,
        user.id,
    )

    assert result is not None
    assert result.status.value == "archived"


@pytest.mark.anyio
async def test_conversation_repository_cannot_archive_another_users_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)
    another_user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Private conversation",
    )

    await repository.create(conversation)

    result = await repository.archive_for_user(
        conversation.id,
        another_user.id,
    )

    assert result is None


@pytest.mark.anyio
async def test_conversation_repository_deletes_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Delete test",
    )

    await repository.create(conversation)

    deleted = await repository.delete_for_user(
        conversation.id,
        user.id,
    )

    retrieved = await repository.get_by_id(
        conversation.id,
        user.id,
    )

    assert deleted is True
    assert retrieved is None


@pytest.mark.anyio
async def test_conversation_repository_cannot_delete_another_users_conversation(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)
    another_user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Private conversation",
    )

    await repository.create(conversation)

    deleted = await repository.delete_for_user(
        conversation.id,
        another_user.id,
    )

    assert deleted is False


@pytest.mark.anyio
async def test_deleting_conversation_cascades_to_messages(
    db_session: AsyncSession,
) -> None:
    repository = SQLAlchemyConversationRepository(db_session)
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="Conversation with messages",
    )

    await repository.create(conversation)

    message = MessageModel(
        id=uuid4(),
        conversation_id=conversation.id,
        role=MessageRole.USER,
        content="Test message",
        metadata_={},
    )

    db_session.add(message)
    await db_session.commit()

    deleted = await repository.delete_for_user(
        conversation.id,
        user.id,
    )

    result = await db_session.execute(
        select(MessageModel).where(MessageModel.conversation_id == conversation.id)
    )

    assert deleted is True
    assert result.scalar_one_or_none() is None


@pytest.mark.anyio
async def test_deleting_user_cascades_to_conversations_and_messages(
    db_session: AsyncSession,
) -> None:
    user = await create_test_user(db_session)

    conversation = Conversation(
        user_id=user.id,
        title="User cascade test",
    )

    conversation_repository = SQLAlchemyConversationRepository(db_session)
    await conversation_repository.create(conversation)

    message = MessageModel(
        id=uuid4(),
        conversation_id=conversation.id,
        role=MessageRole.USER,
        content="Message to be deleted",
        metadata_={},
    )

    db_session.add(message)
    await db_session.commit()

    await db_session.execute(delete(UserModel).where(UserModel.id == user.id))
    await db_session.commit()

    remaining_conversations = await db_session.execute(
        select(ConversationModel).where(ConversationModel.user_id == user.id)
    )
    remaining_messages = await db_session.execute(
        select(MessageModel).where(MessageModel.conversation_id == conversation.id)
    )

    assert remaining_conversations.scalar_one_or_none() is None
    assert remaining_messages.scalar_one_or_none() is None
