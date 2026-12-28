from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class DeleteConversationUseCase:
    """Use case for deleting a conversation."""

    def __init__(
        self,
        repository: ConversationRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> None:
        """Delete a conversation owned by the requesting user."""

        deleted = await self._repository.delete_for_user(
            conversation_id=conversation_id,
            user_id=user_id,
        )

        if not deleted:
            raise AppException(
                code="CONVERSATION_NOT_FOUND",
                message="Conversation not found",
                status_code=404,
            )
