"""Socrates Tutor Agent - asks questions, never gives answers."""

from __future__ import annotations

from typing import Any

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task
from lumina.core.prompts import get_prompt_manager


class SocratesTutor:
    """Socratic tutor that asks questions to guide learning.

    This agent NEVER gives direct answers. It only asks questions
    that guide the student to discover knowledge themselves.
    """

    def __init__(
        self,
        llm_provider: LLMProvider | None = None,
    ) -> None:
        self._llm = llm_provider
        self._prompt_manager = get_prompt_manager()

    @property
    def llm(self) -> LLMProvider:
        """Lazy initialize LLM provider."""
        if self._llm is None:
            self._llm = get_llm_provider()
        return self._llm

    async def generate_question(
        self,
        topic: str,
        layer: int,
        knowledge_context: str,
        conversation_history: list[dict[str, str]],
        layer_scores: list[dict[str, Any]] | None = None,
    ) -> str:
        """Generate a Socratic question for the given topic and layer.

        Args:
            topic: The topic being tested
            layer: Current layer (1=surface, 2=mechanism, 3=application, 4=critical)
            knowledge_context: Relevant knowledge from knowledge base
            conversation_history: Previous conversation messages
            layer_scores: Scores from previous layers

        Returns:
            A Socratic question string
        """
        # Build conversation context
        history_text = ""
        if conversation_history:
            history_text = "\n\n对话历史：\n"
            for msg in conversation_history[-6:]:  # Last 6 messages
                role = "学生" if msg.get("role") == "user" else "导师"
                history_text += f"{role}: {msg.get('content', '')}\n"

        # Build layer context
        layer_names = {
            1: "概念定义层 - 检验学生是否能准确描述核心概念",
            2: "对比辨析层 - 检验学生是否理解概念间的异同和权衡",
            3: "工程边界层 - 检验学生是否理解概念的局限性和实际应用",
            4: "批判反思层 - 检验学生是否能评价和质疑",
        }
        layer_desc = layer_names.get(layer, layer_names[1])

        # Build prompt
        system_prompt = self._prompt_manager.get_system_prompt(
            "Socrates Agent",
            topic=topic,
            layer=f"第{layer}层：{layer_desc}",
            knowledge_context=knowledge_context,
        )

        # Add instruction for this specific question
        user_message = f"""现在请针对主题「{topic}」提出一个第{layer}层的问题。

当前层级目标：{layer_desc}

{history_text}

请提出一个启发式问题，引导学生思考。记住：
1. 不要直接给出答案
2. 问题要具体、有针对性
3. 根据学生之前的回答调整问题难度"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = await self.llm.generate(
            messages=messages,
            model=get_model_for_task("socrates_question"),
            temperature=0.7,
        )

        return response

    async def generate_hint(
        self,
        topic: str,
        layer: int,
        current_question: str,
        student_answer: str,
        knowledge_context: str,
    ) -> str:
        """Generate a hint when the student is stuck.

        Args:
            topic: The topic being tested
            layer: Current layer
            current_question: The question student is stuck on
            student_answer: Student's attempt at answering
            knowledge_context: Relevant knowledge

        Returns:
            A hint string (clue, not answer)
        """
        system_prompt = self._prompt_manager.get_system_prompt(
            "Socrates Agent",
            topic=topic,
            layer=f"第{layer}层",
            knowledge_context=knowledge_context,
        )

        user_message = f"""学生在回答这个问题时卡住了：

问题：{current_question}

学生的回答：{student_answer}

请给出一个引导性的提示（Hint），帮助学生找到思考方向。
注意：
1. 提示是线索，不是答案
2. 引导学生从某个角度思考
3. 不要直接告诉学生正确答案"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = await self.llm.generate(
            messages=messages,
            model=get_model_for_task("socrates_question"),
            temperature=0.7,
        )

        return response
