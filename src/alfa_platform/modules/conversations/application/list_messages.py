from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.message import Message
from alfa_platform.modules.conversations.domain.message_repositories import (
    MessageRepository,
)


class ListMessagesUseCase:
    """Use case for listing conversation messages."""

    def __init__(
        self,
        repository: MessageRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        conversation_id: UUID,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message]:
        """Return messages belonging to a user's conversation."""

        if not 1 <= limit <= 100:
            raise AppException(
                code="INVALID_PAGINATION",
                message="Limit must be between 1 and 100",
                status_code=422,
            )

        if offset < 0:
            raise AppException(
                code="INVALID_PAGINATION",
                message="Offset cannot be negative",
                status_code=422,
            )

        messages = await self._repository.list_by_conversation_for_user(
            conversation_id=conversation_id,
            user_id=user_id,
            limit=limit,
            offset=offset,
        )

        if messages is None:
            raise AppException(
                code="CONVERSATION_NOT_FOUND",
                message="Conversation not found",
                status_code=404,
            )

        return messages
