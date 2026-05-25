"""Configuration loading with Pydantic Settings."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


# Default paths (src/lumina/config.py -> parent chain to project root)
# __file__ = .../hr-mock/src/lumina/config.py
# parent = .../hr-mock/src/lumina
# parent.parent = .../hr-mock/src
# parent.parent.parent = .../hr-mock (project root)
DEFAULT_CONFIG_DIR = Path(__file__).parent.parent.parent / "configs"
DEFAULT_KB_DIR = Path(__file__).parent.parent.parent / "knowledge_base"


class LLMConfig(BaseModel):
    """LLM configuration."""
    default_provider: str = "google"
    model_routing: dict[str, str] = Field(default_factory=lambda: {
        "news_summary": "gemini-2.0-flash",
        "debate_argument": "gemini-2.0-flash",
        "debate_synthesis": "gemini-2.0-flash",
        "socrates_question": "gemini-2.0-flash",
        "observer_eval": "gemini-2.0-flash",
        "cartographer_merge": "gemini-2.0-flash",
        "report_generation": "gemini-2.0-flash",
    })
    temperature: dict[str, float] = Field(default_factory=lambda: {
        "creative": 0.8,
        "analytical": 0.2,
    })
    api_keys: dict[str, str] = Field(default_factory=dict)


class EmbeddingConfig(BaseModel):
    """Embedding configuration."""
    model: str = "text-embedding-3-small"
    dimensions: int = 512
    provider: str = "openai"


class VectorDBConfig(BaseModel):
    """Vector database configuration."""
    provider: str = "chromadb"
    persist_dir: str = str(DEFAULT_KB_DIR.parent / "data" / "chromadb")
    distance_metric: str = "cosine"


class NewsConfig(BaseModel):
    """News module configuration."""
    schedule: str = "0 8 * * *"
    sources: list[dict[str, Any]] = Field(default_factory=list)
    filter: dict[str, Any] = Field(default_factory=lambda: {
        "top_k": 8,
        "similarity_threshold": 0.3,
    })
    debate: dict[str, Any] = Field(default_factory=lambda: {
        "rounds": 2,
        "max_tokens_per_turn": 800,
    })


class SocratesConfig(BaseModel):
    """Socrates module configuration."""
    default_max_layers: int = 3
    max_questions_per_layer: int = 5
    max_hints_per_layer: int = 2
    scoring_rubric: dict[str, float] = Field(default_factory=lambda: {
        "follow_up_threshold": 4,
        "hint_threshold": 7,
        "pass_threshold": 7,
    })
    spaced_repetition: dict[str, Any] = Field(default_factory=lambda: {
        "algorithm": "sm2",
        "initial_interval_days": 3,
        "easy_bonus": 1.3,
    })


class CartographerConfig(BaseModel):
    """Cartographer module configuration."""
    dedup_threshold: float = 0.92
    merge_strategy: str = "append_only"
    auto_tag_count: int = 5


class AppConfig(BaseModel):
    """Application configuration."""
    name: str = "Lumina-Scholar"
    version: str = "0.1.0"
    data_dir: str = str(DEFAULT_KB_DIR.parent / "data")
    knowledge_base_dir: str = str(DEFAULT_KB_DIR)
    log_level: str = "INFO"


class Settings(BaseSettings):
    """Main settings class."""
    app: AppConfig = Field(default_factory=AppConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    embedding: EmbeddingConfig = Field(default_factory=EmbeddingConfig)
    vector_db: VectorDBConfig = Field(default_factory=VectorDBConfig)
    news: NewsConfig = Field(default_factory=NewsConfig)
    socrates: SocratesConfig = Field(default_factory=SocratesConfig)
    cartographer: CartographerConfig = Field(default_factory=CartographerConfig)

    model_config = {
        "env_prefix": "LUMINA_",
        "env_nested_delimiter": "__",
    }


def load_yaml_config(config_path: Path) -> dict[str, Any]:
    """Load configuration from YAML file."""
    if not config_path.exists():
        return {}
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def get_settings(config_dir: Path | None = None) -> Settings:
    """Get settings instance with YAML config loaded."""
    config_dir = config_dir or DEFAULT_CONFIG_DIR

    # Load main settings
    settings_data = load_yaml_config(config_dir / "settings.yaml")

    # Ensure llm section exists
    if "llm" not in settings_data:
        settings_data["llm"] = {}
    if "api_keys" not in settings_data["llm"]:
        settings_data["llm"]["api_keys"] = {}

    # Load API keys from environment (override YAML if env exists)
    if google_key := os.getenv("GOOGLE_API_KEY"):
        settings_data["llm"]["api_keys"]["google"] = google_key
    if openai_key := os.getenv("OPENAI_API_KEY"):
        settings_data["llm"]["api_keys"]["openai"] = openai_key
    if xiaomi_key := os.getenv("XIAOMI_API_KEY"):
        settings_data["llm"]["api_keys"]["xiaomi"] = xiaomi_key

    return Settings(**settings_data)


# Singleton instance
_settings: Settings | None = None


def get_settings_cached(config_dir: Path | None = None) -> Settings:
    """Get cached settings instance."""
    global _settings
    if _settings is None:
        _settings = get_settings(config_dir)
    return _settings
