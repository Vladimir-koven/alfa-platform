from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class GetConversationUseCase:
    """Use case for retrieving a conversation."""

    def __init__(
        self,
        repository: ConversationRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation:
        """Retrieve a conversation owned by the requesting user."""

        conversation = await self._repository.get_by_id(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if conversation is None:
            raise AppException(
                code="CONVERSATION_NOT_FOUND",
                message="Conversation not found",
                status_code=404,
            )

        return conversation
