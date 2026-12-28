class LLMProviderError(Exception):
    """Base exception for language model provider errors."""


class LLMAuthenticationError(LLMProviderError):
    """Raised when authentication with the provider fails."""


class LLMRateLimitError(LLMProviderError):
    """Raised when the provider rate limit is exceeded."""


class LLMTimeoutError(LLMProviderError):
    """Raised when the provider request times out."""


class LLMResponseError(LLMProviderError):
    """Raised when the provider returns an invalid response."""
