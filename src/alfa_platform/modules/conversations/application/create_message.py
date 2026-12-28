from typing import Any
from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.message import (
    Message,
    MessageRole,
)
from alfa_platform.modules.conversations.domain.message_repositories import (
    MessageRepository,
)


class CreateMessageUseCase:
    """Use case for creating a user message."""

    def __init__(
        self,
        repository: MessageRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        conversation_id: UUID,
        user_id: UUID,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> Message:
        """Create and persist a user message."""

        try:
            message = Message(
                conversation_id=conversation_id,
                role=MessageRole.USER,
                content=content,
                metadata=metadata or {},
            )
        except ValueError as exc:
            raise AppException(
                code="INVALID_MESSAGE_CONTENT",
                message=str(exc),
                status_code=422,
            ) from exc

        result = await self._repository.create_for_user(
            message=message,
            user_id=user_id,
        )

        if result is None:
            raise AppException(
                code="CONVERSATION_NOT_FOUND",
                message="Conversation not found",
                status_code=404,
            )

        return result
