"""Evaluation report generator for Socrates self-testing."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from lumina.schema import EvaluationResult, Severity, WeaknessEntry


class EvaluationReportGenerator:
    """Generates evaluation reports from self-test sessions."""

    def __init__(
        self,
        reports_dir: Path | None = None,
        weakness_log_path: Path | None = None,
    ) -> None:
        self._reports_dir = reports_dir or Path("knowledge_base/daily_briefs")
        self._weakness_log_path = weakness_log_path or Path("knowledge_base/weakness_log/weakness_log.yaml")

    def generate_report(
        self,
        topic_id: str,
        topic_title: str,
        layer_scores: list[dict[str, Any]],
        conversation_history: list[dict[str, str]],
        weakness_entries: list[WeaknessEntry],
        hint_count: int = 0,
    ) -> EvaluationResult:
        """Generate an evaluation report.

        Args:
            topic_id: Topic identifier
            topic_title: Topic title
            layer_scores: Scores for each layer
            conversation_history: Full conversation history
            weakness_entries: Discovered weaknesses
            hint_count: Total hints given

        Returns:
            EvaluationResult with scores and recommendations
        """
        # Calculate overall score (1-5)
        if layer_scores:
            avg_score = sum(s.get("score", 0) for s in layer_scores) / len(layer_scores)
            # Convert from 0-10 to 1-5
            overall_score = min(5, max(1, round(avg_score / 2)))
        else:
            overall_score = 1

        # Extract strengths, weaknesses, confusions, insights
        strengths = []
        weaknesses = []
        confusions = []
        insights = []

        for entry in weakness_entries:
            if entry.score >= 7:
                strengths.append(entry.gap)
            else:
                weaknesses.append(entry.gap)

        # Calculate next review date based on spaced repetition
        next_review = self._calculate_next_review(overall_score, 0)

        return EvaluationResult(
            topic_id=topic_id,
            topic_title=topic_title,
            overall_score=overall_score,
            layer_scores=layer_scores,
            strengths=strengths,
            weaknesses=weaknesses,
            confusions=confusions,
            insights=insights,
            recommended_review_date=next_review,
            weakness_entries=weakness_entries,
        )

    def _calculate_next_review(self, score: float, review_count: int) -> datetime:
        """Calculate next review date based on spaced repetition.

        Args:
            score: Mastery score (1-5)
            review_count: Number of previous reviews

        Returns:
            Next review datetime
        """
        # Simple SM-2 inspired algorithm
        if score <= 2:
            # Poor mastery: review in 1 day
            interval = 1
        elif score <= 3:
            # Fair mastery: review in 3 days
            interval = 3
        elif score <= 4:
            # Good mastery: review in 7 days
            interval = 7
        else:
            # Excellent mastery: review in 14 days
            interval = 14

        # Adjust based on review count
        if review_count > 0:
            interval = min(90, interval * (2 ** min(review_count, 5)))

        return datetime.now() + timedelta(days=interval)

    def to_markdown(self, result: EvaluationResult) -> str:
        """Convert evaluation result to Markdown format.

        Args:
            result: Evaluation result

        Returns:
            Markdown string
        """
        # Star rating
        stars = "⭐" * int(result.overall_score) + "☆" * (5 - int(result.overall_score))

        # Layer scores table
        layer_table = ""
        if result.layer_scores:
            layer_table = "\n### 各层得分\n\n| 层级 | 分数 | 反馈 |\n|------|------|------|\n"
            for ls in result.layer_scores:
                layer_num = ls.get("layer", "?")
                score = ls.get("score", 0)
                feedback = ls.get("feedback", "")
                layer_table += f"| 第{layer_num}层 | {score}/10 | {feedback} |\n"

        # Strengths
        strengths_text = ""
        if result.strengths:
            strengths_text = "\n".join(f"- {s}" for s in result.strengths)
        else:
            strengths_text = "- （暂无）"

        # Weaknesses
        weaknesses_text = ""
        if result.weaknesses:
            weaknesses_text = "\n".join(f"- {w}" for w in result.weaknesses)
        else:
            weaknesses_text = "- （无）"

        # Confusions
        confusions_text = ""
        if result.confusions:
            confusions_text = "\n".join(f"- {c}" for c in result.confusions)
        else:
            confusions_text = "- （无）"

        # Insights
        insights_text = ""
        if result.insights:
            insights_text = "\n".join(f"- {i}" for i in result.insights)
        else:
            insights_text = "- （无）"

        # Review date
        review_date = "待定"
        if result.recommended_review_date:
            review_date = result.recommended_review_date.strftime("%Y-%m-%d")

        markdown = f"""## 📊 自测评估报告

- **日期**：{datetime.now().strftime("%Y-%m-%d %H:%M")}
- **知识点**：{result.topic_title}
- **整体掌握度**：{stars}（{result.overall_score}/5）

### ✅ 答对的点

{strengths_text}

### ❌ 遗漏的点

{weaknesses_text}

### ⚠️ 需纠正的理解

{confusions_text}

### 💡 独到见解

{insights_text}
{layer_table}
### 📅 下次复习日期

- {review_date}
"""
        return markdown

    def save_report(
        self,
        result: EvaluationResult,
        save_weakness_log: bool = True,
    ) -> Path:
        """Save evaluation report to files.

        Args:
            result: Evaluation result
            save_weakness_log: Whether to update weakness log

        Returns:
            Path to the saved report
        """
        # Ensure directories exist
        self._reports_dir.mkdir(parents=True, exist_ok=True)

        # Save markdown report
        report_path = self._reports_dir / f"{datetime.now().strftime('%Y-%m-%d')}_{result.topic_id}_report.md"
        report_content = self.to_markdown(result)
        report_path.write_text(report_content, encoding="utf-8")

        # Update weakness log
        if save_weakness_log:
            self._update_weakness_log(result)

        return report_path

    def _update_weakness_log(self, result: EvaluationResult) -> None:
        """Update the weakness log file.

        Args:
            result: Evaluation result containing weakness entries
        """
        # Ensure directory exists
        self._weakness_log_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing log
        if self._weakness_log_path.exists():
            try:
                with open(self._weakness_log_path, encoding="utf-8") as f:
                    log_data = yaml.safe_load(f) or {}
            except Exception:
                log_data = {}
        else:
            log_data = {"version": "1.0", "entries": []}

        if "entries" not in log_data:
            log_data["entries"] = []

        # Create new entry
        entry = {
            "id": f"wl-{datetime.now().strftime('%Y%m%d')}-{len(log_data['entries']) + 1:03d}",
            "timestamp": datetime.now().isoformat() + "Z",
            "topic_id": result.topic_id,
            "topic_title": result.topic_title,
            "overall_score": result.overall_score,
            "recommended_review_date": result.recommended_review_date.isoformat() + "Z" if result.recommended_review_date else None,
            "review_count": 0,
            "last_review": None,
            "weaknesses": [],
        }

        # Add weakness details
        for we in result.weaknesses:
            entry["weaknesses"].append({
                "gap": we,
                "severity": "medium",
            })

        log_data["entries"].append(entry)

        # Save updated log
        with open(self._weakness_log_path, "w", encoding="utf-8") as f:
            yaml.dump(log_data, f, allow_unicode=True, default_flow_style=False)
