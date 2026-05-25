"""Synthesizer Agent - combines advocate and critic arguments."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task


@dataclass
class DebateResult:
    """Result of a debate on an article."""
    title: str
    url: str
    advocate_argument: str
    critic_argument: str
    synthesis: str
    confidence_score: float
    key_claims: list[dict[str, Any]]


class SynthesizerAgent:
    """Synthesizes advocate and critic arguments into a balanced conclusion."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider

    @property
    def llm(self) -> LLMProvider:
        if self._llm is None:
            self._llm = get_llm_provider()
        return self._llm

    async def synthesize(
        self,
        title: str,
        abstract: str,
        advocate_argument: str,
        critic_argument: str,
    ) -> DebateResult:
        """Synthesize debate arguments into a conclusion.

        Args:
            title: Paper title
            abstract: Paper abstract
            advocate_argument: Advocate's argument
            critic_argument: Critic's critique

        Returns:
            DebateResult with synthesis
        """
        prompt = f"""请综合以下关于论文「{title}」的辩论双方观点，给出一个平衡的结论。

论文摘要：{abstract[:300]}

布道师的观点：
{advocate_argument[:500]}

怀疑派的质疑：
{critic_argument[:500]}

请输出：
1. 综合评价（200-300字）
2. 可信度评分（0-1，其中 1 表示非常可信）
3. 2-3 个关键论点

格式：
综合评价：...
可信度：0.X
关键论点：
- 论点1
- 论点2"""

        messages = [{"role": "user", "content": prompt}]

        response = await self.llm.generate(
            messages=messages,
            model=get_model_for_task("debate_synthesis"),
            temperature=0.5,
        )

        # Parse response
        synthesis, confidence, claims = self._parse_response(response)

        return DebateResult(
            title=title,
            url="",
            advocate_argument=advocate_argument,
            critic_argument=critic_argument,
            synthesis=synthesis,
            confidence_score=confidence,
            key_claims=claims,
        )

    def _parse_response(
        self,
        response: str,
    ) -> tuple[str, float, list[dict[str, Any]]]:
        """Parse synthesizer response.

        Args:
            response: LLM response

        Returns:
            Tuple of (synthesis, confidence, claims)
        """
        synthesis = ""
        confidence = 0.7
        claims = []

        lines = response.split("\n")
        current_section = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if "综合评价" in line:
                current_section = "synthesis"
                synthesis = line.split("：", 1)[-1].strip() if "：" in line else ""
            elif "可信度" in line:
                current_section = None
                # Extract number
                import re
                numbers = re.findall(r"[\d.]+", line)
                if numbers:
                    confidence = min(1.0, float(numbers[0]))
            elif "关键论点" in line:
                current_section = "claims"
            elif line.startswith("-") or line.startswith("*"):
                if current_section == "claims":
                    claims.append({"claim": line.lstrip("-* ").strip()})
                elif current_section == "synthesis":
                    synthesis += " " + line.lstrip("-* ").strip()
            elif current_section == "synthesis":
                synthesis += " " + line

        return synthesis.strip(), confidence, claims
