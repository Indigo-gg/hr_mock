"""Semantic deduplication for knowledge fragments."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lumina.knowledge.vector import VectorIndex
from lumina.schema import KnowledgeFragment, RouteDecision


@dataclass
class DedupResult:
    """Result of deduplication check."""
    decision: RouteDecision
    similarity: float
    matched_id: str | None = None
    matched_text: str | None = None
    reason: str = ""


class Deduper:
    """Semantic deduplication using vector similarity.

    Similarity thresholds:
    - >= 0.95: Duplicate (skip)
    - 0.75 - 0.95: Partial overlap (merge)
    - 0.40 - 0.75: Cross-topic link
    - < 0.40: New content
    """

    def __init__(
        self,
        vector_index: VectorIndex | None = None,
        duplicate_threshold: float = 0.95,
        merge_threshold: float = 0.75,
        link_threshold: float = 0.40,
    ) -> None:
        self._vector_index = vector_index or VectorIndex()
        self._duplicate_threshold = duplicate_threshold
        self._merge_threshold = merge_threshold
        self._link_threshold = link_threshold

    async def check_duplicate(
        self,
        fragment: KnowledgeFragment,
        top_k: int = 3,
    ) -> DedupResult:
        """Check if a knowledge fragment is duplicate of existing content.

        Args:
            fragment: Knowledge fragment to check
            top_k: Number of similar items to retrieve

        Returns:
            DedupResult with decision and similarity score
        """
        # Search for similar content
        results = self._vector_index.search(
            query=fragment.content,
            top_k=top_k,
        )

        if not results:
            return DedupResult(
                decision=RouteDecision.NEW,
                similarity=0.0,
                reason="No existing content found",
            )

        # Check the most similar result
        best_match = results[0]
        similarity = 1.0 - best_match["distance"]  # Convert distance to similarity

        # Determine decision based on similarity
        if similarity >= self._duplicate_threshold:
            return DedupResult(
                decision=RouteDecision.DUPLICATE,
                similarity=similarity,
                matched_id=best_match["id"],
                matched_text=best_match["text"],
                reason=f"Nearly identical content found (similarity: {similarity:.2f})",
            )
        elif similarity >= self._merge_threshold:
            return DedupResult(
                decision=RouteDecision.EXTEND,
                similarity=similarity,
                matched_id=best_match["id"],
                matched_text=best_match["text"],
                reason=f"Partial overlap detected (similarity: {similarity:.2f})",
            )
        elif similarity >= self._link_threshold:
            return DedupResult(
                decision=RouteDecision.LINK,
                similarity=similarity,
                matched_id=best_match["id"],
                matched_text=best_match["text"],
                reason=f"Related content found (similarity: {similarity:.2f})",
            )
        else:
            return DedupResult(
                decision=RouteDecision.NEW,
                similarity=similarity,
                reason=f"No significant overlap (similarity: {similarity:.2f})",
            )

    async def find_related(
        self,
        content: str,
        top_k: int = 5,
        min_similarity: float = 0.3,
    ) -> list[dict[str, Any]]:
        """Find related content in the knowledge base.

        Args:
            content: Content to find relations for
            top_k: Maximum number of results
            min_similarity: Minimum similarity threshold

        Returns:
            List of related content dicts
        """
        results = self._vector_index.search(
            query=content,
            top_k=top_k,
        )

        # Filter by minimum similarity
        related = []
        for result in results:
            similarity = 1.0 - result["distance"]
            if similarity >= min_similarity:
                related.append({
                    **result,
                    "similarity": similarity,
                })

        return related
