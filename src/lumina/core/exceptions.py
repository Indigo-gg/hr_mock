"""Custom exceptions for Lumina-Scholar."""


class LuminaError(Exception):
    """Base exception for Lumina-Scholar."""
    pass


class ConfigError(LuminaError):
    """Configuration related errors."""
    pass


class LLMProviderError(LuminaError):
    """LLM provider related errors."""
    pass


class LLMRateLimitError(LLMProviderError):
    """Rate limit exceeded."""
    pass


class KnowledgeBaseError(LuminaError):
    """Knowledge base related errors."""
    pass


class DuplicateKnowledgeError(KnowledgeBaseError):
    """Duplicate knowledge detected."""
    pass


class ConflictError(KnowledgeBaseError):
    """Knowledge conflict detected."""
    pass
