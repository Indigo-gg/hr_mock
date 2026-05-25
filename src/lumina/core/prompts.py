"""Prompt template management."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


# Default prompts directory (src/lumina/core/prompts.py -> parent chain to project root)
# __file__ = .../hr-mock/src/lumina/core/prompts.py
# parent = .../hr-mock/src/lumina/core
# parent.parent = .../hr-mock/src/lumina
# parent.parent.parent = .../hr-mock/src
# parent.parent.parent.parent = .../hr-mock (project root)
DEFAULT_PROMPTS_DIR = Path(__file__).parent.parent.parent.parent / "configs" / "prompts"


class PromptTemplate:
    """A single prompt template."""

    def __init__(
        self,
        name: str,
        system_prompt: str,
        version: str = "1.0",
        description: str = "",
        variables: dict[str, str] | None = None,
    ) -> None:
        self.name = name
        self.system_prompt = system_prompt
        self.version = version
        self.description = description
        self.variables = variables or {}

    def render(self, **kwargs: Any) -> str:
        """Render the prompt template with variables."""
        prompt = self.system_prompt
        for key, value in kwargs.items():
            prompt = prompt.replace(f"{{{{{key}}}}}", str(value))
        return prompt


class PromptManager:
    """Manages prompt templates loaded from YAML files."""

    def __init__(self, prompts_dir: Path | None = None) -> None:
        self._prompts_dir = prompts_dir or DEFAULT_PROMPTS_DIR
        self._templates: dict[str, PromptTemplate] = {}
        self._loaded = False

    def _load_templates(self) -> None:
        """Load all prompt templates from the prompts directory."""
        if self._loaded:
            return

        if not self._prompts_dir.exists():
            self._loaded = True
            return

        for yaml_file in self._prompts_dir.glob("*.yaml"):
            try:
                with open(yaml_file, encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                if data and "name" in data and "system_prompt" in data:
                    template = PromptTemplate(
                        name=data["name"],
                        system_prompt=data["system_prompt"],
                        version=data.get("version", "1.0"),
                        description=data.get("description", ""),
                        variables=data.get("variables"),
                    )
                    self._templates[template.name] = template
            except Exception:
                # Skip invalid files
                pass

        self._loaded = True

    def get(self, name: str) -> PromptTemplate | None:
        """Get a prompt template by name."""
        self._load_templates()
        return self._templates.get(name)

    def get_system_prompt(self, name: str, **kwargs: Any) -> str:
        """Get rendered system prompt by name.

        Args:
            name: Template name
            **kwargs: Variables to render in the template

        Returns:
            Rendered system prompt string

        Raises:
            KeyError: If template not found
        """
        template = self.get(name)
        if template is None:
            raise KeyError(f"Prompt template '{name}' not found")
        return template.render(**kwargs)

    def list_templates(self) -> list[str]:
        """List all available template names."""
        self._load_templates()
        return list(self._templates.keys())


# Singleton instance
_prompt_manager: PromptManager | None = None


def get_prompt_manager(prompts_dir: Path | None = None) -> PromptManager:
    """Get or create the singleton PromptManager instance."""
    global _prompt_manager
    if _prompt_manager is None:
        _prompt_manager = PromptManager(prompts_dir)
    return _prompt_manager
