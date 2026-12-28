from abc import ABC, abstractmethod
from uuid import UUID

from alfa_platform.modules.conversations.domain.entities import Conversation
from alfa_platform.modules.conversations.domain.message import Message


class ConversationRepository(ABC):
    """Contract for conversation persistence operations."""

    @abstractmethod
    async def create(self, conversation: Conversation) -> Conversation:
        """Persist a new conversation."""
        ...

    @abstractmethod
    async def get_by_id(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        """Retrieve a conversation belonging to a specific user."""
        ...

    @abstractmethod
    async def list_by_user(
        self,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Conversation]:
        """List conversations belonging to a specific user."""
        ...

    @abstractmethod
    async def rename_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        title: str,
    ) -> Conversation | None:
        """Rename a conversation if it belongs to the specified user."""
        ...

    @abstractmethod
    async def archive_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> Conversation | None:
        """Archive a conversation if it belongs to the specified user."""
        ...

    @abstractmethod
    async def delete_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
    ) -> bool:
        """Delete a conversation if it belongs to the specified user."""


class MessageRepository(ABC):
    """Contract for message persistence operations."""

    @abstractmethod
    async def create_for_user(
        self,
        message: Message,
        user_id: UUID,
    ) -> Message | None: ...

    @abstractmethod
    async def list_by_conversation_for_user(
        self,
        conversation_id: UUID,
        user_id: UUID,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Message] | None: ...
