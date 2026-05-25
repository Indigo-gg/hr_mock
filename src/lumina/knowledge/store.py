"""Knowledge base store - manages Markdown files with YAML Front Matter."""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml


class KnowledgeStore:
    """Manages knowledge base Markdown files with YAML Front Matter."""

    def __init__(self, base_dir: Path | None = None) -> None:
        self._base_dir = base_dir or Path("knowledge_base")

    @property
    def base_dir(self) -> Path:
        """Get the base directory."""
        return self._base_dir

    def list_topics(self, subcategory: str | None = None) -> list[Path]:
        """List all topic files in the knowledge base.

        Args:
            subcategory: Optional subcategory to filter by

        Returns:
            List of Path objects for topic files
        """
        search_dir = self._base_dir
        if subcategory:
            search_dir = self._base_dir / subcategory

        if not search_dir.exists():
            return []

        return sorted(search_dir.glob("**/*.md"))

    def read_file(self, file_path: Path) -> dict[str, Any]:
        """Read a knowledge file and parse its Front Matter.

        Args:
            file_path: Path to the Markdown file

        Returns:
            Dict with 'frontmatter' and 'content' keys
        """
        if not file_path.exists():
            return {"frontmatter": {}, "content": ""}

        text = file_path.read_text(encoding="utf-8")

        # Parse YAML Front Matter
        frontmatter, content = self._parse_frontmatter(text)

        return {
            "frontmatter": frontmatter,
            "content": content,
            "path": str(file_path),
        }

    def write_file(
        self,
        file_path: Path,
        frontmatter: dict[str, Any],
        content: str,
    ) -> Path:
        """Write a knowledge file with Front Matter.

        Args:
            file_path: Path to write to
            frontmatter: YAML frontmatter data
            content: Markdown content

        Returns:
            Path to the written file
        """
        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Build file content
        yaml_str = yaml.dump(frontmatter, allow_unicode=True, default_flow_style=False)
        full_content = f"---\n{yaml_str}---\n\n{content}"

        file_path.write_text(full_content, encoding="utf-8")
        return file_path

    def update_file(
        self,
        file_path: Path,
        frontmatter_updates: dict[str, Any] | None = None,
        content_append: str | None = None,
    ) -> Path:
        """Update an existing knowledge file.

        Args:
            file_path: Path to the file
            frontmatter_updates: Updates to merge into frontmatter
            content_append: Content to append

        Returns:
            Path to the updated file
        """
        # Read existing file
        existing = self.read_file(file_path)

        # Merge frontmatter
        frontmatter = existing["frontmatter"]
        if frontmatter_updates:
            frontmatter.update(frontmatter_updates)

        # Update timestamp
        frontmatter["updated_at"] = datetime.now().isoformat()

        # Build content
        content = existing["content"]
        if content_append:
            content += f"\n\n{content_append}"

        return self.write_file(file_path, frontmatter, content)

    def find_by_id(self, topic_id: str) -> Path | None:
        """Find a topic file by its ID.

        Args:
            topic_id: Topic ID to find

        Returns:
            Path if found, None otherwise
        """
        for file_path in self.list_topics():
            data = self.read_file(file_path)
            if data["frontmatter"].get("id") == topic_id:
                return file_path
        return None

    def find_by_tags(self, tags: list[str]) -> list[Path]:
        """Find topics matching any of the given tags.

        Args:
            tags: Tags to search for

        Returns:
            List of matching file paths
        """
        results = []
        for file_path in self.list_topics():
            data = self.read_file(file_path)
            file_tags = data["frontmatter"].get("tags", [])
            if any(t in file_tags for t in tags):
                results.append(file_path)
        return results

    def _parse_frontmatter(self, text: str) -> tuple[dict[str, Any], str]:
        """Parse YAML Front Matter from Markdown text.

        Args:
            text: Full Markdown text

        Returns:
            Tuple of (frontmatter dict, content string)
        """
        # Match YAML front matter between --- markers
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)

        if match:
            yaml_str = match.group(1)
            content = match.group(2).strip()
            try:
                frontmatter = yaml.safe_load(yaml_str) or {}
            except yaml.YAMLError:
                frontmatter = {}
        else:
            frontmatter = {}
            content = text.strip()

        return frontmatter, content

    def add_knowledge(
        self,
        fragment: dict[str, Any],
        category: str = "topics",
    ) -> Path:
        """Add a knowledge fragment to the knowledge base.

        Args:
            fragment: Knowledge fragment with title, content, tags, etc.
            category: Category subdirectory

        Returns:
            Path to the created/updated file
        """
        title = fragment.get("title", "Untitled")
        # Generate topic_id from title
        topic_id = self._generate_topic_id(title)

        # Check if similar topic exists
        existing_path = self.find_by_id(topic_id)
        if existing_path:
            # Update existing file
            content_append = f"\n\n## 更新记录 ({fragment.get('created', 'today')})\n\n{fragment.get('content', '')}"
            return self.update_file(
                existing_path,
                content_append=content_append,
            )

        # Create new topic
        return self.create_topic(
            topic_id=topic_id,
            title=title,
            content=fragment.get("content", ""),
            tags=fragment.get("tags", []),
            source=fragment.get("source", "manual"),
            category=category,
        )

    def _generate_topic_id(self, title: str) -> str:
        """Generate a topic ID from title.

        Args:
            title: Topic title

        Returns:
            Topic ID string
        """
        # Simple ID generation: lowercase, replace spaces with hyphens
        topic_id = title.lower().strip()
        topic_id = re.sub(r"[^\w\s-]", "", topic_id)
        topic_id = re.sub(r"[\s_]+", "-", topic_id)
        topic_id = re.sub(r"-+", "-", topic_id)
        return topic_id[:50]  # Limit length

    def create_topic(
        self,
        topic_id: str,
        title: str,
        content: str = "",
        tags: list[str] | None = None,
        source: str = "manual",
        category: str = "topics",
    ) -> Path:
        """Create a new topic file.

        Args:
            topic_id: Unique topic identifier
            title: Topic title
            content: Initial content
            tags: Tags for the topic
            source: Source of the topic
            category: Category subdirectory

        Returns:
            Path to the created file
        """
        now = datetime.now().isoformat()

        frontmatter = {
            "id": topic_id,
            "title": title,
            "tags": tags or [],
            "created_at": now,
            "updated_at": now,
            "sources": [source],
            "status": "seed",
            "mastery": 0,
            "review_count": 0,
            "next_review": None,
            "related_to": [],
        }

        if not content:
            content = f"# {title}\n\n## 一句话定义\n\n> （待补充）\n\n## 核心原理\n\n（待补充）\n\n## 关键要点\n\n（待补充）"

        file_path = self._base_dir / category / f"{topic_id}.md"
        return self.write_file(file_path, frontmatter, content)
