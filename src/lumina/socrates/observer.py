"""Observer Agent - silently evaluates student answers."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from lumina.core.llm_provider import LLMProvider, get_llm_provider, get_model_for_task
from lumina.core.prompts import get_prompt_manager


@dataclass
class ObserverEvaluation:
    """Result of observer evaluation."""
    score: int  # 0-10
    hits: list[str]
    misses: list[str]
    confusions: list[str]
    insights: list[str]
    feedback: str
    route: str  # follow_up, hint, next_layer, end


class ObserverAgent:
    """Silent observer that evaluates student answers in the background.

    This agent NEVER interacts with the student directly.
    It only evaluates answers and provides routing decisions.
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

    async def evaluate_answer(
        self,
        topic: str,
        layer: int,
        question: str,
        student_answer: str,
        standard_answer: str,
        hint_count: int,
        question_count: int,
        max_questions: int,
    ) -> ObserverEvaluation:
        """Evaluate a student's answer against the standard.

        Args:
            topic: The topic being tested
            layer: Current layer
            question: The question asked
            student_answer: Student's response
            standard_answer: Reference answer from knowledge base
            hint_count: Hints given so far
            question_count: Questions asked so far
            max_questions: Maximum questions for this layer

        Returns:
            ObserverEvaluation with score, feedback, and routing decision
        """
        system_prompt = self._prompt_manager.get_system_prompt(
            "Observer Agent",
            topic=topic,
            layer=f"第{layer}层",
            standard_answer=standard_answer,
            student_answer=student_answer,
            hint_count=str(hint_count),
            question_count=str(question_count),
            max_questions=str(max_questions),
        )

        user_message = f"""请评估学生对以下问题的回答：

问题：{question}

学生回答：{student_answer}

标准答案要点：{standard_answer}

请按照要求的 JSON 格式输出评估结果。"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ]

        response = await self.llm.generate(
            messages=messages,
            model=get_model_for_task("observer_eval"),
            temperature=0.2,  # Low temperature for consistent evaluation
        )

        # Parse JSON response
        return self._parse_evaluation(response)

    def _parse_evaluation(self, response: str) -> ObserverEvaluation:
        """Parse the JSON evaluation response.

        Args:
            response: Raw LLM response

        Returns:
            ObserverEvaluation parsed from JSON
        """
        # Try to extract JSON from response
        try:
            # Find JSON block in response
            json_start = response.find("{")
            json_end = response.rfind("}") + 1
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                data = json.loads(json_str)
            else:
                # Fallback: create default evaluation
                data = {}
        except json.JSONDecodeError:
            data = {}

        # Extract fields with defaults
        score = data.get("score", 5)
        if not isinstance(score, (int, float)):
            score = 5
        score = max(0, min(10, int(score)))

        return ObserverEvaluation(
            score=score,
            hits=data.get("hits", []),
            misses=data.get("misses", []),
            confusions=data.get("confusions", []),
            insights=data.get("insights", []),
            feedback=data.get("feedback", "评估完成"),
            route=data.get("route", self._determine_route(score)),
        )

    def _determine_route(self, score: int) -> str:
        """Determine routing based on score.

        Args:
            score: Evaluation score (0-10)

        Returns:
            Route decision string
        """
        if score >= 7:
            return "next_layer"
        elif score >= 4:
            return "hint"
        else:
            return "follow_up"
