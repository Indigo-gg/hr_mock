"""Enhanced topic selector with spaced repetition and weakness priority."""

from __future__ import annotations

import random
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from lumina.schema import Severity, TopicInfo
from lumina.socrates.spaced_repetition import ReviewState, SpacedRepetitionCalculator


# Default topic pool
DEFAULT_TOPIC_POOL = [
    {"id": "rag_overview", "title": "RAG（检索增强生成）", "tags": ["RAG", "LLM", "检索"]},
    {"id": "transformer_attention", "title": "Transformer 中的 Attention 机制", "tags": ["Transformer", "Attention"]},
    {"id": "agent_architecture", "title": "Agent 架构设计", "tags": ["Agent", "LLM", "架构"]},
    {"id": "prompt_engineering", "title": "Prompt Engineering 高级技巧", "tags": ["Prompt", "LLM"]},
    {"id": "vector_database", "title": "向量数据库原理与应用", "tags": ["向量数据库", "Embedding"]},
    {"id": "llm_fine_tuning", "title": "LLM Fine-tuning 方法", "tags": ["Fine-tuning", "LLM"]},
    {"id": "multi_agent_collaboration", "title": "多智能体协作模式", "tags": ["Agent", "多智能体"]},
    {"id": "knowledge_graph", "title": "知识图谱与语义检索", "tags": ["知识图谱", "语义"]},
]


class TopicSelector:
    """Selects topics for Socrates self-testing.

    Selection strategy (three-layer priority):
    1. Weakness priority (spaced repetition) - 70% weight
    2. New knowledge verification - 20% weight
    3. Random coverage - 10% weight
    """

    def __init__(
        self,
        weakness_log_path: Path | None = None,
        knowledge_base_path: Path | None = None,
        daily_briefs_path: Path | None = None,
    ) -> None:
        self._weakness_log_path = weakness_log_path or Path("knowledge_base/weakness_log/weakness_log.yaml")
        self._knowledge_base_path = knowledge_base_path or Path("knowledge_base")
        self._daily_briefs_path = daily_briefs_path or Path("knowledge_base/daily_briefs")
        self._topic_pool = DEFAULT_TOPIC_POOL.copy()
        self._sr_calculator = SpacedRepetitionCalculator()

    def select_topic(
        self,
        preferred_topic: str | None = None,
    ) -> TopicInfo:
        """Select a topic for testing.

        Args:
            preferred_topic: User-specified topic (optional)

        Returns:
            TopicInfo for the selected topic
        """
        # If user specified a topic, try to find it
        if preferred_topic:
            topic = self._find_topic(preferred_topic)
            if topic:
                return topic

        # Get all candidates with priority scores
        candidates = self._get_candidates_with_priority()

        if candidates:
            # Select based on weighted priority
            return self._select_by_priority(candidates)

        # Fallback: random from topic pool
        return self._select_random()

    def _get_candidates_with_priority(self) -> list[tuple[TopicInfo, float]]:
        """Get all candidate topics with priority scores.

        Returns:
            List of (TopicInfo, priority_score) tuples
        """
        candidates = []

        # 1. Weakness candidates (highest priority)
        weakness_candidates = self._get_weakness_candidates()
        candidates.extend(weakness_candidates)

        # 2. New knowledge candidates
        new_knowledge_candidates = self._get_new_knowledge_candidates()
        candidates.extend(new_knowledge_candidates)

        # 3. Random pool candidates (lowest priority)
        for topic in self._topic_pool:
            topic_info = TopicInfo(
                id=topic["id"],
                title=topic["title"],
                source="random",
            )
            # Low priority for random topics
            candidates.append((topic_info, 0.1))

        return candidates

    def _get_weakness_candidates(self) -> list[tuple[TopicInfo, float]]:
        """Get candidates from weakness log with priority scores.

        Returns:
            List of (TopicInfo, priority_score) tuples
        """
        if not self._weakness_log_path or not self._weakness_log_path.exists():
            return []

        try:
            with open(self._weakness_log_path, encoding="utf-8") as f:
                weakness_log = yaml.safe_load(f) or {}
        except Exception:
            return []

        entries = weakness_log.get("entries", [])
        if not entries:
            return []

        candidates = []
        now = datetime.now()

        for entry in entries:
            topic_id = entry.get("topic_id", "unknown")
            topic_title = entry.get("topic_title", "Unknown")

            # Create ReviewState from entry
            review_state = self._entry_to_review_state(entry)

            # Get severity weight
            severity = entry.get("weaknesses", [{}])[0].get("severity", "medium")
            severity_weight = {"high": 2.0, "medium": 1.0, "low": 0.5}.get(severity, 1.0)

            # Calculate priority score
            priority = self._sr_calculator.get_priority_score(review_state, severity_weight)

            # Check if due for review
            if self._sr_calculator.is_due_for_review(review_state):
                priority = max(priority, 5.0)  # Minimum priority for due items

            topic_info = TopicInfo(
                id=topic_id,
                title=topic_title,
                last_reviewed=review_state.last_review,
                next_review=review_state.next_review,
                review_count=review_state.repetitions,
                easiness_factor=review_state.easiness_factor,
                interval_days=review_state.interval_days,
                severity=Severity(severity) if severity in Severity.__members__.values() else Severity.MEDIUM,
                source="weakness_log",
            )

            candidates.append((topic_info, priority))

        return candidates

    def _entry_to_review_state(self, entry: dict[str, Any]) -> ReviewState:
        """Convert weakness log entry to ReviewState.

        Args:
            entry: Weakness log entry

        Returns:
            ReviewState
        """
        topic_id = entry.get("topic_id", "unknown")

        # Parse next review date
        next_review = None
        if review_date_str := entry.get("recommended_review_date"):
            try:
                next_review = datetime.fromisoformat(review_date_str.replace("Z", "+00:00"))
                if next_review.tzinfo:
                    next_review = next_review.replace(tzinfo=None)
            except (ValueError, TypeError):
                pass

        # Parse last review
        last_review = None
        if last_review_str := entry.get("last_review"):
            try:
                last_review = datetime.fromisoformat(last_review_str.replace("Z", "+00:00"))
                if last_review.tzinfo:
                    last_review = last_review.replace(tzinfo=None)
            except (ValueError, TypeError):
                pass

        return ReviewState(
            topic_id=topic_id,
            easiness_factor=entry.get("easiness_factor", 2.5),
            interval_days=entry.get("interval_days", 0),
            repetitions=entry.get("review_count", 0),
            last_review=last_review,
            next_review=next_review,
        )

    def _get_new_knowledge_candidates(self) -> list[tuple[TopicInfo, float]]:
        """Get candidates from recent DailyBriefs.

        Returns:
            List of (TopicInfo, priority_score) tuples
        """
        if not self._daily_briefs_path or not self._daily_briefs_path.exists():
            return []

        candidates = []

        # Look for recent briefs (last 7 days)
        for brief_file in sorted(self._daily_briefs_path.glob("*.md"), reverse=True)[:7]:
            try:
                content = brief_file.read_text(encoding="utf-8")

                # Extract testable topics from brief
                # Simple heuristic: look for headers
                lines = content.split("\n")
                for line in lines:
                    if line.startswith("## ") or line.startswith("### "):
                        topic_title = line.lstrip("#").strip()
                        if len(topic_title) > 5:  # Filter out too short titles
                            topic_id = topic_title.lower().replace(" ", "_")[:20]
                            topic_info = TopicInfo(
                                id=topic_id,
                                title=topic_title,
                                source="daily_brief",
                            )
                            # Medium priority for new knowledge
                            candidates.append((topic_info, 0.5))
            except Exception:
                continue

        return candidates[:5]  # Limit to 5 candidates

    def _select_by_priority(self, candidates: list[tuple[TopicInfo, float]]) -> TopicInfo:
        """Select a topic based on weighted priority.

        Args:
            candidates: List of (TopicInfo, priority_score) tuples

        Returns:
            Selected TopicInfo
        """
        if not candidates:
            return self._select_random()

        # Normalize weights
        total_weight = sum(w for _, w in candidates)
        if total_weight == 0:
            return self._select_random()

        # Weighted random selection
        r = random.uniform(0, total_weight)
        cumulative = 0.0

        for topic_info, weight in candidates:
            cumulative += weight
            if r <= cumulative:
                return topic_info

        # Fallback
        return candidates[0][0]

    def _find_topic(self, topic_name: str) -> TopicInfo | None:
        """Find a specific topic by name or ID.

        Args:
            topic_name: Topic name or ID to find

        Returns:
            TopicInfo if found, None otherwise
        """
        topic_name_lower = topic_name.lower()

        # Search in topic pool
        for topic in self._topic_pool:
            if (
                topic_name_lower in topic["id"].lower()
                or topic_name_lower in topic["title"].lower()
            ):
                return TopicInfo(
                    id=topic["id"],
                    title=topic["title"],
                    source="manual",
                )

        # If not found in pool, create a custom topic
        return TopicInfo(
            id=topic_name.lower().replace(" ", "_"),
            title=topic_name,
            source="manual",
        )

    def _select_random(self) -> TopicInfo:
        """Select a random topic from the pool.

        Returns:
            Random TopicInfo
        """
        topic = random.choice(self._topic_pool)
        return TopicInfo(
            id=topic["id"],
            title=topic["title"],
            source="random",
        )

    def get_topic_pool(self) -> list[dict[str, Any]]:
        """Get the current topic pool.

        Returns:
            List of topic dicts
        """
        return self._topic_pool.copy()

    def add_topic(self, topic_id: str, title: str, tags: list[str] | None = None) -> None:
        """Add a topic to the pool.

        Args:
            topic_id: Unique topic identifier
            title: Topic title
            tags: Optional tags
        """
        self._topic_pool.append({
            "id": topic_id,
            "title": title,
            "tags": tags or [],
        })

    def update_review_state(
        self,
        topic_id: str,
        quality: int,
    ) -> None:
        """Update review state after a test session.

        Args:
            topic_id: Topic that was tested
            quality: Quality of response (0-5)
        """
        # Load weakness log
        if not self._weakness_log_path or not self._weakness_log_path.exists():
            return

        try:
            with open(self._weakness_log_path, encoding="utf-8") as f:
                weakness_log = yaml.safe_load(f) or {}
        except Exception:
            return

        entries = weakness_log.get("entries", [])

        # Find and update the entry
        for entry in entries:
            if entry.get("topic_id") == topic_id:
                # Get current state
                review_state = self._entry_to_review_state(entry)

                # Calculate new state
                new_state = self._sr_calculator.calculate_next_review(review_state, quality)

                # Update entry
                entry["easiness_factor"] = new_state.easiness_factor
                entry["interval_days"] = new_state.interval_days
                entry["review_count"] = new_state.repetitions
                entry["last_review"] = new_state.last_review.isoformat() + "Z" if new_state.last_review else None
                entry["recommended_review_date"] = new_state.next_review.isoformat() + "Z" if new_state.next_review else None

                break

        # Save updated log
        with open(self._weakness_log_path, "w", encoding="utf-8") as f:
            yaml.dump(weakness_log, f, allow_unicode=True, default_flow_style=False)
