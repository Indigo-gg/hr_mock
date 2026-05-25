"""Incremental merger for knowledge fragments."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from lumina.knowledge.store import KnowledgeStore
from lumina.schema import KnowledgeFragment


class Merger:
    """Merges knowledge fragments into existing knowledge files.

    Core principle: append_only - never modify or delete existing content.
    """

    def __init__(
        self,
        store: KnowledgeStore | None = None,
    ) -> None:
        self._store = store or KnowledgeStore()

    async def merge(
        self,
        fragment: KnowledgeFragment,
        target_file: Path,
    ) -> dict[str, Any]:
        """Merge a fragment into an existing knowledge file.

        Args:
            fragment: Knowledge fragment to merge
            target_file: Target file to merge into

        Returns:
            Dict with merge result details
        """
        # Read existing file
        existing = self._store.read_file(target_file)

        if not existing["content"]:
            # File doesn't exist, create it
            return await self._create_new(fragment, target_file)

        # Determine merge strategy
        merge_type = self._determine_merge_type(fragment, existing)

        if merge_type == "append_section":
            return await self._append_to_section(fragment, target_file, existing)
        elif merge_type == "new_section":
            return await self._add_new_section(fragment, target_file, existing)
        else:  # enrich
            return await self._enrich_content(fragment, target_file, existing)

    async def _create_new(
        self,
        fragment: KnowledgeFragment,
        target_file: Path,
    ) -> dict[str, Any]:
        """Create a new knowledge file from fragment.

        Args:
            fragment: Knowledge fragment
            target_file: Target file path

        Returns:
            Merge result dict
        """
        now = datetime.now().isoformat()

        frontmatter = {
            "id": target_file.stem,
            "title": fragment.metadata.get("title", target_file.stem),
            "tags": fragment.tags,
            "created_at": now,
            "updated_at": now,
            "sources": [fragment.source_ref],
            "status": "seed",
        }

        content = f"## 核心概念\n\n{fragment.content}\n\n"
        content += f"<!-- added: {now}, source: {fragment.source.value} -->\n"

        self._store.write_file(target_file, frontmatter, content)

        return {
            "action": "created",
            "file": str(target_file),
            "source": fragment.source.value,
        }

    def _determine_merge_type(
        self,
        fragment: KnowledgeFragment,
        existing: dict[str, Any],
    ) -> str:
        """Determine how to merge the fragment.

        Args:
            fragment: Knowledge fragment
            existing: Existing file data

        Returns:
            Merge type: append_section, new_section, or enrich
        """
        content = existing["content"]

        # Check if there's a matching section
        if "## 核心概念" in content and "概念" in fragment.metadata.get("section", ""):
            return "append_section"
        elif "## 关键要点" in content and "要点" in fragment.metadata.get("section", ""):
            return "append_section"
        else:
            return "new_section"

    async def _append_to_section(
        self,
        fragment: KnowledgeFragment,
        target_file: Path,
        existing: dict[str, Any],
    ) -> dict[str, Any]:
        """Append content to an existing section.

        Args:
            fragment: Knowledge fragment
            target_file: Target file path
            existing: Existing file data

        Returns:
            Merge result dict
        """
        now = datetime.now().isoformat()
        content = existing["content"]

        # Find the section to append to
        section_marker = "## 核心概念"
        if section_marker in content:
            # Find the next section header or end of file
            section_start = content.index(section_marker)
            next_section = content.find("\n## ", section_start + len(section_marker))

            if next_section == -1:
                # Append at end of file
                insert_pos = len(content)
            else:
                insert_pos = next_section

            # Insert new content
            new_content = (
                content[:insert_pos].rstrip()
                + f"\n\n{fragment.content}\n"
                + f"<!-- added: {now}, source: {fragment.source.value} -->\n"
                + content[insert_pos:]
            )
        else:
            # No matching section, append at end
            new_content = (
                content
                + f"\n\n{fragment.content}\n"
                + f"<!-- added: {now}, source: {fragment.source.value} -->\n"
            )

        # Update frontmatter
        frontmatter = existing["frontmatter"]
        frontmatter["updated_at"] = now
        if fragment.source_ref not in frontmatter.get("sources", []):
            frontmatter.setdefault("sources", []).append(fragment.source_ref)

        self._store.write_file(target_file, frontmatter, new_content)

        return {
            "action": "appended",
            "file": str(target_file),
            "source": fragment.source.value,
        }

    async def _add_new_section(
        self,
        fragment: KnowledgeFragment,
        target_file: Path,
        existing: dict[str, Any],
    ) -> dict[str, Any]:
        """Add a new section to the file.

        Args:
            fragment: Knowledge fragment
            target_file: Target file path
            existing: Existing file data

        Returns:
            Merge result dict
        """
        now = datetime.now().isoformat()
        content = existing["content"]

        # Add new section at the end
        section_title = fragment.metadata.get("section", "补充信息")
        new_section = f"\n\n## {section_title}\n\n{fragment.content}\n"
        new_section += f"<!-- added: {now}, source: {fragment.source.value} -->\n"

        new_content = content + new_section

        # Update frontmatter
        frontmatter = existing["frontmatter"]
        frontmatter["updated_at"] = now
        if fragment.source_ref not in frontmatter.get("sources", []):
            frontmatter.setdefault("sources", []).append(fragment.source_ref)

        self._store.write_file(target_file, frontmatter, new_content)

        return {
            "action": "new_section",
            "file": str(target_file),
            "section": section_title,
            "source": fragment.source.value,
        }

    async def _enrich_content(
        self,
        fragment: KnowledgeFragment,
        target_file: Path,
        existing: dict[str, Any],
    ) -> dict[str, Any]:
        """Enrich existing content with additional details.

        Args:
            fragment: Knowledge fragment
            target_file: Target file path
            existing: Existing file data

        Returns:
            Merge result dict
        """
        # For now, use the same logic as new_section
        return await self._add_new_section(fragment, target_file, existing)
