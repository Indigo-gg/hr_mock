"""arXiv data source for fetching academic papers."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any

import httpx

from lumina.news.sources.base import DataSource, RawArticle


# arXiv API endpoint
ARXIV_API_URL = "https://export.arxiv.org/api/query"

# Namespace for arXiv Atom feed
ARXIV_NS = {"atom": "http://www.w3.org/2005/Atom"}


class ArxivSource(DataSource):
    """Fetches papers from arXiv API."""

    def __init__(
        self,
        categories: list[str] | None = None,
        keywords: list[str] | None = None,
    ) -> None:
        self._categories = categories or ["cs.AI", "cs.CL", "cs.LG"]
        self._keywords = keywords or ["large language model", "RAG", "agent"]

    def get_name(self) -> str:
        return "arxiv"

    async def fetch(
        self,
        since: datetime | None = None,
        max_results: int = 50,
    ) -> list[RawArticle]:
        """Fetch papers from arXiv.

        Args:
            since: Only fetch papers after this date
            max_results: Maximum number of results

        Returns:
            List of RawArticle objects
        """
        # Build search query
        query = self._build_query()

        # Make API request
        params = {
            "search_query": query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }

        async with httpx.AsyncClient() as client:
            response = await client.get(ARXIV_API_URL, params=params, timeout=30.0)
            response.raise_for_status()

        # Parse XML response
        return self._parse_response(response.text)

    def _build_query(self) -> str:
        """Build arXiv search query.

        Returns:
            Query string
        """
        # Category query
        cat_query = " OR ".join(f"cat:{cat}" for cat in self._categories)

        # Keyword query (in title or abstract)
        keyword_queries = []
        for kw in self._keywords[:5]:  # Limit keywords
            keyword_queries.append(f'ti:"{kw}"')
            keyword_queries.append(f'abs:"{kw}"')
        kw_query = " OR ".join(keyword_queries)

        # Combine with AND
        return f"({cat_query}) AND ({kw_query})"

    def _parse_response(self, xml_text: str) -> list[RawArticle]:
        """Parse arXiv API XML response.

        Args:
            xml_text: XML response text

        Returns:
            List of RawArticle objects
        """
        articles = []

        try:
            root = ET.fromstring(xml_text)
        except ET.ParseError:
            return articles

        for entry in root.findall("atom:entry", ARXIV_NS):
            try:
                article = self._parse_entry(entry)
                if article:
                    articles.append(article)
            except Exception:
                continue

        return articles

    def _parse_entry(self, entry: ET.Element) -> RawArticle | None:
        """Parse a single arXiv entry.

        Args:
            entry: XML entry element

        Returns:
            RawArticle or None if parsing fails
        """
        # Extract fields
        title = self._get_text(entry, "atom:title", "").strip().replace("\n", " ")
        abstract = self._get_text(entry, "atom:summary", "").strip().replace("\n", " ")
        url = self._get_text(entry, "atom:id", "")

        if not title or not url:
            return None

        # Extract authors
        authors = []
        for author in entry.findall("atom:author", ARXIV_NS):
            name = self._get_text(author, "atom:name", "")
            if name:
                authors.append(name)

        # Extract published date
        published_str = self._get_text(entry, "atom:published", "")
        published_date = None
        if published_str:
            try:
                published_date = datetime.fromisoformat(published_str.replace("Z", "+00:00"))
            except ValueError:
                pass

        # Extract categories/tags
        tags = []
        for category in entry.findall("atom:category", ARXIV_NS):
            term = category.get("term", "")
            if term:
                tags.append(term)

        return RawArticle(
            title=title,
            content=abstract,
            url=url,
            timestamp=datetime.now(),
            source_name="arxiv",
            authors=authors,
            abstract=abstract,
            published_date=published_date,
            tags=tags,
        )

    def _get_text(self, element: ET.Element, path: str, default: str = "") -> str:
        """Get text content from XML element.

        Args:
            element: Parent element
            path: XPath expression
            default: Default value

        Returns:
            Text content
        """
        child = element.find(path, ARXIV_NS)
        if child is not None and child.text:
            return child.text
        return default

    def is_available(self) -> bool:
        """Check if arXiv API is available."""
        return True  # arXiv API is always available
