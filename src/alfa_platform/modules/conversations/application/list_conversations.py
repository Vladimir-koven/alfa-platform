from uuid import UUID

from alfa_platform.core.exceptions import AppException
from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.repositories import (
    ConversationRepository,
)


class ListConversationsUseCase:
    """Use case for listing user conversations."""

    def __init__(
        self,
        repository: ConversationRepository,
    ) -> None:
        self._repository = repository

    async def execute(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Conversation]:
        """Return a paginated list of user conversations."""

        if not 1 <= limit <= 100:
            raise AppException(
                code="INVALID_PAGINATION_LIMIT",
                message="Limit must be between 1 and 100",
                status_code=422,
            )

        if offset < 0:
            raise AppException(
                code="INVALID_PAGINATION_OFFSET",
                message="Offset cannot be negative",
                status_code=422,
            )

        return await self._repository.list_by_user(
            user_id=user_id,
            limit=limit,
            offset=offset,
        )
