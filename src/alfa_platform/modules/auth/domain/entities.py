from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(slots=True)
class User:
    email: str
    password_hash: str
    id: UUID = field(default_factory=uuid4)
    is_active: bool = True
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        self.email = self.email.strip().lower()

        if not self.email:
            raise ValueError("Email cannot be empty")

        if len(self.email) > 320:
            raise ValueError("Email cannot exceed 320 characters")

        if not self.password_hash:
            raise ValueError("Password hash cannot be empty")

    def deactivate(self) -> None:
        self.is_active = False

    def activate(self) -> None:
        self.is_active = True
