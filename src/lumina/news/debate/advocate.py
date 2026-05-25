"""Advocate Agent - argues for the value of a paper."""

from __future__ import annotations

from typing import Any

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task
from lumina.core.prompts import get_prompt_manager


class AdvocateAgent:
    """Advocate Agent that argues for the value and innovation of a paper."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider
        self._prompt_manager = get_prompt_manager()

    @property
    def llm(self) -> LLMProvider:
        if self._llm is None:
            self._llm = get_llm_provider()
        return self._llm

    async def argue(
        self,
        title: str,
        abstract: str,
        content: str = "",
        critic_argument: str = "",
    ) -> str:
        """Generate an advocacy argument for a paper.

        Args:
            title: Paper title
            abstract: Paper abstract
            content: Full paper content (optional)
            critic_argument: Previous critic argument to respond to

        Returns:
            Advocacy argument string
        """
        system_prompt = self._prompt_manager.get_system_prompt(
            "Advocate Agent",
            title=title,
            abstract=abstract,
            content=content or abstract,
            critic_argument=critic_argument or "（这是第一轮，还没有质疑）",
        )

        if critic_argument:
            user_message = f"""怀疑派提出了以下质疑：

{critic_argument}

请针对这些质疑进行回应，同时补充你的论证。保持积极但理性的态度。"""
        else:
            user_message = f"""请分析这篇论文的核心创新点和潜在价值。

论文标题：{title}
论文摘要：{abstract}

请从以下角度进行论证：
1. 核心创新点是什么？
2. 解决了什么关键问题？
3. 有什么潜在应用前景？"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = await self.llm.generate(
            messages=messages,
            model=get_model_for_task("debate_argument"),
            temperature=0.8,
            max_tokens=800,
        )

        return response
