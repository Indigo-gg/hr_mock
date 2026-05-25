"""Interest filter for news articles."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task
from lumina.news.sources.base import RawArticle


# Default interest profile
DEFAULT_INTEREST_PROFILE = {
    "high_priority": [
        "Agent 架构设计与编排",
        "RAG 系统优化",
        "LLM 推理与对齐",
        "多智能体协作",
    ],
    "low_priority": [
        "通用 NLP 任务",
        "模型压缩与量化",
    ],
    "ignore": [
        "纯数学理论推导",
        "计算机视觉",
    ],
    "filter": {
        "relevance_threshold": 7,
        "top_k": 5,
    },
}


class InterestFilter:
    """Filters articles based on user interest profile."""

    def __init__(
        self,
        profile_path: Path | None = None,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self._profile_path = profile_path or Path("configs/interest_profile.yaml")
        self._llm = llm_provider
        self._profile = self._load_profile()

    @property
    def llm(self) -> LLMProvider:
        """Lazy initialize LLM provider."""
        if self._llm is None:
            self._llm = get_llm_provider()
        return self._llm

    def _load_profile(self) -> dict[str, Any]:
        """Load interest profile from YAML."""
        if self._profile_path.exists():
            try:
                with open(self._profile_path, encoding="utf-8") as f:
                    return yaml.safe_load(f) or DEFAULT_INTEREST_PROFILE
            except Exception:
                pass
        return DEFAULT_INTEREST_PROFILE.copy()

    async def filter_articles(
        self,
        articles: list[RawArticle],
        top_k: int | None = None,
    ) -> list[dict[str, Any]]:
        """Filter articles based on interest profile.

        Args:
            articles: List of articles to filter
            top_k: Maximum number of articles to return

        Returns:
            List of filtered articles with relevance scores
        """
        if not articles:
            return []

        # Get filter settings
        filter_settings = self._profile.get("filter", {})
        threshold = filter_settings.get("relevance_threshold", 7)
        k = top_k or filter_settings.get("top_k", 5)

        # Score each article
        scored_articles = []
        for article in articles:
            score, reason = await self._score_article(article)
            if score >= threshold:
                scored_articles.append({
                    "article": article,
                    "relevance_score": score,
                    "match_reason": reason,
                })

        # Sort by score and take top_k
        scored_articles.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored_articles[:k]

    async def _score_article(
        self,
        article: RawArticle,
    ) -> tuple[float, str]:
        """Score an article based on interest profile.

        Args:
            article: Article to score

        Returns:
            Tuple of (score, reason)
        """
        # Build prompt for LLM
        high_priority = self._profile.get("high_priority", [])
        low_priority = self._profile.get("low_priority", [])
        ignore = self._profile.get("ignore", [])

        prompt = f"""请评估以下论文与用户兴趣的相关性。

用户高度关注的领域：
{chr(10).join(f'- {p}' for p in high_priority)}

用户一般关注的领域：
{chr(10).join(f'- {p}' for p in low_priority)}

用户忽略的领域：
{chr(10).join(f'- {p}' for p in ignore)}

论文标题：{article.title}
论文摘要：{article.abstract[:500]}

请输出一个 0-10 的相关度评分和简短理由。
格式：分数|理由

示例：8|这篇论文讨论了 RAG 系统的优化，与用户高度关注的领域相关。"""

        messages = [{"role": "user", "content": prompt}]

        try:
            response = await self.llm.generate(
                messages=messages,
                model=get_model_for_task("news_summary"),
                temperature=0.3,
            )

            # Parse response
            return self._parse_score_response(response)
        except Exception:
            # Default score if LLM fails
            return 5.0, "无法评估相关性"

    def _parse_score_response(self, response: str) -> tuple[float, str]:
        """Parse LLM score response.

        Args:
            response: LLM response string

        Returns:
            Tuple of (score, reason)
        """
        # Try to parse "score|reason" format
        if "|" in response:
            parts = response.split("|", 1)
            try:
                score = float(parts[0].strip())
                score = max(0, min(10, score))
                reason = parts[1].strip()
                return score, reason
            except ValueError:
                pass

        # Try to extract a number
        import re
        numbers = re.findall(r"\d+", response)
        if numbers:
            score = min(10, int(numbers[0]))
            return float(score), response[:100]

        return 5.0, response[:100]
