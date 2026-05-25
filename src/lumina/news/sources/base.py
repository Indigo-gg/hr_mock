"""Base class for data sources."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class RawArticle:
    """Raw article from a data source."""
    title: str
    content: str
    url: str
    timestamp: datetime
    source_name: str
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    published_date: datetime | None = None
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class DataSource(ABC):
    """Abstract base class for data sources."""

    @abstractmethod
    def get_name(self) -> str:
        """Get the data source name."""
        ...

    @abstractmethod
    async def fetch(
        self,
        since: datetime | None = None,
        max_results: int = 50,
    ) -> list[RawArticle]:
        """Fetch articles from the source.

        Args:
            since: Only fetch articles after this date
            max_results: Maximum number of results

        Returns:
            List of RawArticle objects
        """
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the data source is available."""
        ...
