"""Intake module - processes incoming knowledge from various sources."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from lumina.config import get_settings_cached
from lumina.knowledge.store import KnowledgeStore
from lumina.news.debate.synthesizer import DebateResult


class IntakeProcessor:
    """Processes incoming knowledge and adds to knowledge base."""

    def __init__(self, knowledge_store: KnowledgeStore | None = None) -> None:
        settings = get_settings_cached()
        self._store = knowledge_store or KnowledgeStore(
            base_dir=Path(settings.app.knowledge_base_dir)
        )

    async def process_daily_brief(
        self,
        debate_results: list[DebateResult],
        date: str | None = None,
    ) -> list[Path]:
        """Process debate results from DailyBrief into knowledge files.

        Args:
            debate_results: List of debate results from DailyBrief
            date: Date string (YYYY-MM-DD)

        Returns:
            List of created/updated knowledge file paths
        """
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")

        created_files = []

        for result in debate_results:
            # Create knowledge fragment from debate result
            fragment = self._debate_to_fragment(result, date)

            # Add to knowledge store
            file_path = self._store.add_knowledge(fragment)
            created_files.append(file_path)

        return created_files

    def _debate_to_fragment(
        self,
        result: DebateResult,
        date: str,
    ) -> dict[str, Any]:
        """Convert debate result to knowledge fragment.

        Args:
            result: Debate result
            date: Date string

        Returns:
            Knowledge fragment dict
        """
        # Extract key claims as bullet points
        key_claims_text = "\n".join(
            f"- {claim.get('claim', '')}" for claim in result.key_claims
        )

        # Build content
        content = f"""## 核心观点

{result.synthesis}

## 关键论点

{key_claims_text}

## 布道师观点

{result.advocate_argument[:500]}

## 怀疑派观点

{result.critic_argument[:500]}
"""

        # Generate tags from title
        tags = self._extract_tags(result.title)

        return {
            "title": result.title,
            "content": content,
            "tags": tags,
            "source": "news",
            "source_url": result.url,
            "confidence_score": result.confidence_score,
            "created": date,
        }

    def _extract_tags(self, title: str) -> list[str]:
        """Extract tags from title.

        Args:
            title: Article title

        Returns:
            List of tags
        """
        # Simple keyword extraction
        keywords = [
            "LLM", "RAG", "Agent", "Transformer", "GPT", "Gemini",
            "知识图谱", "向量", "检索", "生成", "推理", "对齐",
            "多智能体", "强化学习", "微调", "Prompt", "Embedding",
        ]

        tags = []
        title_lower = title.lower()
        for kw in keywords:
            if kw.lower() in title_lower:
                tags.append(kw)

        # Add default tag if none found
        if not tags:
            tags.append("AI研究")

        return tags[:5]  # Limit to 5 tags

    async def process_user_note(
        self,
        note_text: str,
        title: str | None = None,
        tags: list[str] | None = None,
    ) -> Path:
        """Process a user note into knowledge base.

        Args:
            note_text: Note content
            title: Optional title (auto-generated if None)
            tags: Optional tags

        Returns:
            Path to created knowledge file
        """
        date = datetime.now().strftime("%Y-%m-%d")

        if not title:
            # Auto-generate title from first line
            title = note_text.split("\n")[0][:50].strip()
            if not title:
                title = f"笔记 {date}"

        fragment = {
            "title": title,
            "content": note_text,
            "tags": tags or ["用户笔记"],
            "source": "manual",
            "created": date,
        }

        return self._store.add_knowledge(fragment)
