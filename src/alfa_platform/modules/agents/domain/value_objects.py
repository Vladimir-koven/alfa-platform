from dataclasses import dataclass
from enum import StrEnum


class LLMRole(StrEnum):
    """Supported roles for LLM messages."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


@dataclass(frozen=True, slots=True)
class LLMMessage:
    """Message passed to a language model."""

    role: LLMRole
    content: str

    def __post_init__(self) -> None:
        """Validate LLM message content."""

        if not self.content.strip():
            raise ValueError("LLM message content cannot be empty")


@dataclass(frozen=True, slots=True)
class GenerationParameters:
    """Parameters controlling text generation."""

    temperature: float | None = None
    max_output_tokens: int | None = None

    def __post_init__(self) -> None:
        """Validate generation parameters."""

        if self.temperature is not None and not 0 <= self.temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2")

        if self.max_output_tokens is not None and self.max_output_tokens <= 0:
            raise ValueError("Max output tokens must be greater than zero")


@dataclass(frozen=True, slots=True)
class LLMResponse:
    """Normalized response returned by an LLM provider."""

    content: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    finish_reason: str | None = None

    def __post_init__(self) -> None:
        """Validate LLM response."""

        if not self.content.strip():
            raise ValueError("LLM response content cannot be empty")

        if not self.model.strip():
            raise ValueError("LLM response model cannot be empty")

        if self.input_tokens is not None and self.input_tokens < 0:
            raise ValueError("Input tokens cannot be negative")

        if self.output_tokens is not None and self.output_tokens < 0:
            raise ValueError("Output tokens cannot be negative")
