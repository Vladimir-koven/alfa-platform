from uuid import UUID

from sqlalchemy import delete, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from alfa_platform.infrastructure.database.models import ConversationModel
from alfa_platform.modules.conversations.domain.entities import (
    Conversation,
    ConversationStatus,
)
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class SQLAlchemyConversationRepository(ConversationRepository):
    """PostgreSQL implementation of the conversation repository."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @staticmethod
    def _to_domain(model: ConversationModel) -> Conversation:
        """Convert ORM model into a domain entity."""

        return Conversation(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            status=model.status,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    async def create(self, conversation: Conversation) -> Conversation:
        """Persist a new conversation."""

        model = ConversationModel(
            id=conversation.id,
            user_id=conversation.user_id,
            title=conversation.title,
            status=conversation.status,
            created_at=conversation.created_at,
            updated_at=conversation.updated_at,
        )

        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)

        return self._to_domain(model)

    async def get_by_id(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        """Retrieve a conversation belonging to a specific user."""

        statement = select(ConversationModel).where(
            ConversationModel.id == conversation_id,
            ConversationModel.user_id == user_id,
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_domain(model)

    async def list_by_user(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Conversation]:
        """List conversations belonging to a specific user."""

        statement = (
            select(ConversationModel)
            .where(ConversationModel.user_id == user_id)
            .order_by(
                desc(ConversationModel.created_at),
                desc(ConversationModel.id),
            )
            .limit(limit)
            .offset(offset)
        )

        result = await self._session.execute(statement)
        models = result.scalars().all()

        return [self._to_domain(model) for model in models]

    async def rename_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        title: str,
    ) -> Conversation | None:
        """Rename a conversation belonging to a specific user."""

        statement = (
            update(ConversationModel)
            .where(
                ConversationModel.id == conversation_id,
                ConversationModel.user_id == user_id,
            )
            .values(
                title=title,
                updated_at=func.now(),
            )
            .returning(ConversationModel)
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        await self._session.commit()

        if model is None:
            return None

        return self._to_domain(model)

    async def archive_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        """Archive a conversation belonging to a specific user."""

        statement = (
            update(ConversationModel)
            .where(
                ConversationModel.id == conversation_id,
                ConversationModel.user_id == user_id,
            )
            .values(
                status=ConversationStatus.ARCHIVED,
                updated_at=func.now(),
            )
            .returning(ConversationModel)
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        await self._session.commit()

        if model is None:
            return None

        return self._to_domain(model)

    async def delete_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> bool:
        """Delete a conversation belonging to a specific user."""

        statement = delete(ConversationModel).where(
            ConversationModel.id == conversation_id,
            ConversationModel.user_id == user_id,
        )

        result = await self._session.execute(statement)
        await self._session.commit()

        return result.rowcount == 1
