from abc import ABC, abstractmethod
from collections.abc import Sequence

from alfa_platform.modules.agents.domain.value_objects import (
    GenerationParameters,
    LLMMessage,
    LLMResponse,
)


class LLMProvider(ABC):
    """Abstract interface for language model providers."""

    @abstractmethod
    async def generate(
        self,
        messages: Sequence[LLMMessage],
        parameters: GenerationParameters | None = None,
    ) -> LLMResponse:
        """Generate a response from the supplied messages."""
        ...
