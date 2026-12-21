from abc import ABC, abstractmethod
from uuid import UUID

from alfa_platform.modules.conversations.domain.entities import Conversation


class ConversationRepository(ABC):
    """Abstract repository for conversation persistence."""

    @abstractmethod
    async def create(self, conversation: Conversation) -> Conversation:
        """Save a new conversation."""

    @abstractmethod
    async def get_by_id(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        """Get a conversation owned by a specific user."""

    @abstractmethod
    async def list_by_user(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Conversation]:
        """List conversations belonging to a user."""

    @abstractmethod
    async def update(self, conversation: Conversation) -> Conversation:
        """Update an existing conversation."""

    @abstractmethod
    async def delete(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> None:
        """Delete a conversation owned by a specific user."""
