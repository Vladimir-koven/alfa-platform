from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class CreateConversationUseCase:
    """Use case for creating a conversation."""

    def __init__(
        self,
        repository: ConversationRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        user_id: UUID,
        title: str | None = None,
    ) -> Conversation:
        """Create and persist a new conversation."""

        try:
            conversation = Conversation(
                user_id=user_id,
                title=title,
            )
        except ValueError as exc:
            raise AppException(
                code="INVALID_CONVERSATION_TITLE",
                message=str(exc),
                status_code=422,
            ) from exc

        return await self._repository.create(conversation)
