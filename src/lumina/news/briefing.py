"""DailyBrief generator for news module."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from lumina.news.debate.synthesizer import DebateResult


class DailyBriefGenerator:
    """Generates daily knowledge briefs from debate results."""

    def __init__(
        self,
        output_dir: Path | None = None,
    ) -> None:
        self._output_dir = output_dir or Path("knowledge_base/daily_briefs")

    async def generate(
        self,
        debate_results: list[DebateResult],
        date: str | None = None,
    ) -> Path:
        """Generate a daily brief from debate results.

        Args:
            debate_results: List of debate results
            date: Date string (YYYY-MM-DD), defaults to today

        Returns:
            Path to the generated brief file
        """
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")

        # Build markdown content
        content = self._build_markdown(debate_results, date)

        # Save to file
        self._output_dir.mkdir(parents=True, exist_ok=True)
        file_path = self._output_dir / f"{date}_daily_brief.md"
        file_path.write_text(content, encoding="utf-8")

        return file_path

    def _build_markdown(
        self,
        debate_results: list[DebateResult],
        date: str,
    ) -> str:
        """Build markdown content for the daily brief.

        Args:
            debate_results: List of debate results
            date: Date string

        Returns:
            Markdown content
        """
        # Header
        content = f"""# 每日知识简报 - {date}

> 自动生成于 {datetime.now().strftime("%Y-%m-%d %H:%M")}
> 共 {len(debate_results)} 篇精选文章

---

"""

        # Add each article
        for i, result in enumerate(debate_results, 1):
            content += f"""## {i}. {result.title}

**来源**: {result.url}

### 综合评价

{result.synthesis}

**可信度**: {"*" * int(result.confidence_score * 5)} ({result.confidence_score:.1f})

### 布道师观点

{result.advocate_argument[:300]}

### 怀疑派观点

{result.critic_argument[:300]}

### 关键论点

"""
            for claim in result.key_claims:
                content += f"- {claim.get('claim', '')}\n"

            content += "\n---\n\n"

        # Footer
        content += f"""
> 本简报由 Lumina-Scholar 自动生成
> 生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

        return content

    def list_briefs(self) -> list[Path]:
        """List all daily brief files.

        Returns:
            List of brief file paths
        """
        if not self._output_dir.exists():
            return []
        return sorted(self._output_dir.glob("*_daily_brief.md"), reverse=True)

    def get_latest_brief(self) -> Path | None:
        """Get the latest daily brief.

        Returns:
            Path to latest brief, or None if no briefs exist
        """
        briefs = self.list_briefs()
        return briefs[0] if briefs else None
