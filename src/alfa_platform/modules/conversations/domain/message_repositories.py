from abc import ABC, abstractmethod
from uuid import UUID

from alfa_platform.modules.conversations.domain.message import Message


class MessageRepository(ABC):
    """Abstract repository for conversation messages."""

    @abstractmethod
    async def create(self, message: Message) -> Message:
        """Save a new message."""

    @abstractmethod
    async def get_by_id(
        self,
        message_id: UUID,
        conversation_id: UUID,
    ) -> Message | None:
        """Get a message belonging to a specific conversation."""

    @abstractmethod
    async def list_by_conversation(
        self,
        conversation_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message]:
        """Get messages belonging to a conversation."""

    @abstractmethod
    async def delete_by_conversation(
        self,
        conversation_id: UUID,
    ) -> None:
        """Delete all messages belonging to a conversation."""
