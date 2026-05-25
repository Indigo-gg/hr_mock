"""LLM Provider abstraction layer."""

from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any

from lumina.config import get_settings_cached


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """Generate a response from the LLM.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name override
            temperature: Temperature for generation
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response
        """
        ...

    @abstractmethod
    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        ...

    @abstractmethod
    def get_name(self) -> str:
        """Get provider name."""
        ...


class GoogleProvider(LLMProvider):
    """Google Gemini LLM provider."""

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key
        self._client = None

    def _get_client(self):
        """Lazy initialize Google Generative AI client."""
        if self._client is None:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self._api_key)
                self._client = genai
            except ImportError:
                raise ImportError(
                    "google-generativeai package required. "
                    "Install with: pip install google-generativeai"
                )
        return self._client

    async def generate(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """Generate using Google Gemini."""
        client = self._get_client()
        model_name = model or "gemini-2.0-flash"

        # Convert messages to Gemini format
        gemini_messages = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            gemini_messages.append({"role": role, "parts": msg["content"]})

        # Run in executor to avoid blocking
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: client.GenerativeModel(model_name).generate_content(
                gemini_messages,
                generation_config=client.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                ),
            ),
        )

        return response.text

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using Google."""
        client = self._get_client()

        loop = asyncio.get_event_loop()
        embeddings = []

        for text in texts:
            result = await loop.run_in_executor(
                None,
                lambda t=text: client.embed_content(
                    model="models/text-embedding-004",
                    content=t,
                ),
            )
            embeddings.append(result["embedding"])

        return embeddings

    def get_name(self) -> str:
        return "google"


class OpenAIProvider(LLMProvider):
    """OpenAI LLM provider."""

    def __init__(self, api_key: str, base_url: str | None = None) -> None:
        self._api_key = api_key
        self._base_url = base_url
        self._client = None

    def _get_client(self):
        """Lazy initialize OpenAI client."""
        if self._client is None:
            try:
                from openai import AsyncOpenAI
                kwargs = {"api_key": self._api_key}
                if self._base_url:
                    kwargs["base_url"] = self._base_url
                self._client = AsyncOpenAI(**kwargs)
            except ImportError:
                raise ImportError(
                    "openai package required. "
                    "Install with: pip install openai"
                )
        return self._client

    async def generate(
        self,
        messages: list[dict[str, str]],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
    ) -> str:
        """Generate using OpenAI API."""
        client = self._get_client()
        model_name = model or "gpt-4o-mini"

        response = await client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        return response.choices[0].message.content or ""

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings using OpenAI."""
        client = self._get_client()

        response = await client.embeddings.create(
            model="text-embedding-3-small",
            input=texts,
        )

        return [item.embedding for item in response.data]

    def get_name(self) -> str:
        return "openai"


class XiaomiProvider(OpenAIProvider):
    """Xiaomi LLM provider (OpenAI-compatible API)."""

    def __init__(
        self,
        api_key: str,
        base_url: str = "https://token-plan-sgp.xiaomimimo.com/v1",
    ) -> None:
        super().__init__(api_key=api_key, base_url=base_url)

    def get_name(self) -> str:
        return "xiaomi"


# Factory functions

def get_llm_provider(provider_name: str | None = None) -> LLMProvider:
    """Get LLM provider instance.

    Args:
        provider_name: Provider name ('google', 'openai', 'xiaomi').
                      If None, uses default from config.

    Returns:
        LLMProvider instance
    """
    settings = get_settings_cached()
    provider = provider_name or settings.llm.default_provider
    api_keys = settings.llm.api_keys

    if provider == "google":
        api_key = api_keys.get("google")
        if not api_key:
            raise ValueError("Google API key not configured")
        return GoogleProvider(api_key=api_key)

    elif provider == "openai":
        api_key = api_keys.get("openai")
        if not api_key:
            raise ValueError("OpenAI API key not configured")
        return OpenAIProvider(api_key=api_key)

    elif provider == "xiaomi":
        api_key = api_keys.get("xiaomi")
        if not api_key:
            raise ValueError("Xiaomi API key not configured")
        return XiaomiProvider(api_key=api_key)

    else:
        raise ValueError(f"Unknown provider: {provider}")


def get_model_for_task(task: str) -> str:
    """Get model name for a specific task.

    Args:
        task: Task name (e.g., 'news_summary', 'debate_argument')

    Returns:
        Model name string
    """
    settings = get_settings_cached()
    return settings.llm.model_routing.get(task, "gemini-2.0-flash")
