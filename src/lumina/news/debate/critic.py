"""Critic Agent - questions the limitations of a paper."""

from __future__ import annotations

from typing import Any

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task
from lumina.core.prompts import get_prompt_manager


class CriticAgent:
    """Critic Agent that questions the limitations and risks of a paper."""

    def __init__(self, llm_provider: LLMProvider | None = None) -> None:
        self._llm = llm_provider
        self._prompt_manager = get_prompt_manager()

    @property
    def llm(self) -> LLMProvider:
        if self._llm is None:
            self._llm = get_llm_provider()
        return self._llm

    async def critique(
        self,
        title: str,
        abstract: str,
        content: str = "",
        advocate_argument: str = "",
    ) -> str:
        """Generate a critical analysis of a paper.

        Args:
            title: Paper title
            abstract: Paper abstract
            content: Full paper content (optional)
            advocate_argument: Previous advocate argument to respond to

        Returns:
            Critical analysis string
        """
        system_prompt = self._prompt_manager.get_system_prompt(
            "Critic Agent",
            title=title,
            abstract=abstract,
            content=content or abstract,
            advocate_argument=advocate_argument or "（这是第一轮，还没有论点）",
        )

        if advocate_argument:
            user_message = f"""布道师提出了以下论点：

{advocate_argument}

请对这些论点进行质疑和批判性分析。指出：
1. 哪些论点缺乏充分证据？
2. 有哪些潜在的局限性？
3. 实际应用中可能遇到什么问题？"""
        else:
            user_message = f"""请对这篇论文进行批判性分析。

论文标题：{title}
论文摘要：{abstract}

请从以下角度进行质疑：
1. 方法论是否有缺陷？
2. 实验是否充分？
3. 有哪些未解决的问题？"""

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
