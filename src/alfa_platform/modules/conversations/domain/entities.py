from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4


class ConversationStatus(StrEnum):
    """Available conversation lifecycle states."""

    ACTIVE = "active"
    ARCHIVED = "archived"


@dataclass(slots=True)
class Conversation:
    """Domain entity representing a user conversation."""

    user_id: UUID
    id: UUID = field(default_factory=uuid4)
    title: str | None = None
    status: ConversationStatus = ConversationStatus.ACTIVE
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        """Validate conversation data after initialization."""

        if self.title is not None:
            self.title = self._normalize_title(self.title)

    @staticmethod
    def _normalize_title(title: str) -> str:
        """Normalize and validate conversation title."""

        normalized_title = title.strip()

        if not normalized_title:
            raise ValueError("Conversation title cannot be empty")

        if len(normalized_title) > 200:
            raise ValueError("Conversation title cannot exceed 200 characters")

        return normalized_title

    def archive(self) -> None:
        """Archive the conversation."""

        if self.status == ConversationStatus.ARCHIVED:
            return

        self.status = ConversationStatus.ARCHIVED
        self.updated_at = datetime.now(UTC)

    def rename(self, title: str) -> None:
        """Update conversation title."""

        self.title = self._normalize_title(title)
        self.updated_at = datetime.now(UTC)
