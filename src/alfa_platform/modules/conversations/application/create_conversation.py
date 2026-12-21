from uuid import UUID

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

        conversation = Conversation(user_id=user_id)

        if title is not None:
            conversation.rename(title)

        return await self._repository.create(conversation)
