from abc import ABC, abstractmethod
from uuid import UUID

from alfa_platform.modules.conversations.domain.message import Message


class MessageRepository(ABC):
    """Abstract repository for conversation messages."""

    @abstractmethod
    async def create_for_user(
        self,
        message: Message,
        user_id: UUID,
    ) -> Message | None:
        """Create a message if the conversation belongs to the user."""

    @abstractmethod
    async def list_by_conversation_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message] | None:
        """List messages if the conversation belongs to the user."""
