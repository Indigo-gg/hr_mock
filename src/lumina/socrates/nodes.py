"""Socrates graph nodes implementation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from lumina.config import get_settings_cached
from lumina.knowledge.store import KnowledgeStore
from lumina.socrates.evaluator import EvaluationReportGenerator
from lumina.socrates.observer import ObserverAgent
from lumina.socrates.selector import TopicSelector
from lumina.socrates.state import SocratesState
from lumina.socrates.tutor import SocratesTutor


async def select_topic(state: SocratesState) -> dict[str, Any]:
    """Select a topic for testing.

    This node initializes the session by selecting a topic.
    """
    selector = TopicSelector()

    # Check if topic was specified in messages
    topic_specified = None
    for msg in state.get("messages", []):
        if msg.get("role") == "user":
            content = msg.get("content", "")
            if content.startswith("/topic "):
                topic_specified = content[7:].strip()
                break

    topic_info = selector.select_topic(topic_specified)

    # Fetch knowledge context from knowledge base
    knowledge_context = await _fetch_knowledge_context(topic_info.title)

    return {
        "topic_id": topic_info.id,
        "topic_title": topic_info.title,
        "knowledge_context": knowledge_context,
        "current_layer": 1,
        "max_layers": state.get("max_layers", 3),
        "question_count": 0,
        "max_questions_per_layer": state.get("max_questions_per_layer", 5),
        "hint_count": 0,
        "max_hints_per_layer": state.get("max_hints_per_layer", 2),
        "layer_scores": [],
        "weakness_log": [],
        "messages": [{"role": "assistant", "content": f"主题已选定：{topic_info.title}\n\n准备开始自测，我会问你一系列问题来检验你的理解程度。"}],
    }


async def _fetch_knowledge_context(topic_title: str) -> str:
    """Fetch relevant knowledge context from knowledge base.

    Args:
        topic_title: Topic title to search for

    Returns:
        Knowledge context string
    """
    try:
        settings = get_settings_cached()
        store = KnowledgeStore(base_dir=Path(settings.app.knowledge_base_dir))

        # Search for related topics
        topics = store.list_topics()
        context_parts = []

        for topic_path in topics[:20]:  # Limit search
            data = store.read_file(topic_path)
            title = data["frontmatter"].get("title", "")
            # Simple keyword matching
            if any(kw in title.lower() for kw in topic_title.lower().split()):
                content = data["content"][:500]  # First 500 chars
                context_parts.append(f"## {title}\n{content}")

        if context_parts:
            return "\n\n---\n\n".join(context_parts[:3])  # Top 3 matches
    except Exception:
        pass

    return ""


async def ask_question(state: SocratesState) -> dict[str, Any]:
    """Generate and ask a Socratic question."""
    tutor = SocratesTutor()

    question = await tutor.generate_question(
        topic=state["topic_title"],
        layer=state["current_layer"],
        knowledge_context=state.get("knowledge_context", ""),
        conversation_history=state.get("messages", []),
        layer_scores=state.get("layer_scores"),
    )

    return {
        "current_question": question,
        "messages": [{"role": "assistant", "content": question}],
    }


async def evaluate_answer(state: SocratesState) -> dict[str, Any]:
    """Evaluate the student's answer using Observer Agent."""
    observer = ObserverAgent()

    evaluation = await observer.evaluate_answer(
        topic=state["topic_title"],
        layer=state["current_layer"],
        question=state.get("current_question", ""),
        student_answer=state.get("user_response", ""),
        standard_answer=state.get("knowledge_context", "标准答案待补充"),
        hint_count=state.get("hint_count", 0),
        question_count=state.get("question_count", 0),
        max_questions=state.get("max_questions_per_layer", 5),
    )

    # Update state with evaluation results
    new_layer_scores = state.get("layer_scores", []).copy()
    new_layer_scores.append({
        "layer": state["current_layer"],
        "score": evaluation.score,
        "feedback": evaluation.feedback,
    })

    # Track weaknesses
    new_weakness_log = state.get("weakness_log", []).copy()
    for miss in evaluation.misses:
        new_weakness_log.append({
            "topic": state["topic_title"],
            "gap": miss,
            "layer": state["current_layer"],
            "severity": "high" if evaluation.score < 4 else "medium",
        })

    return {
        "layer_scores": new_layer_scores,
        "weakness_log": new_weakness_log,
        "route_decision": evaluation.route,
        "question_count": state.get("question_count", 0) + 1,
    }


async def provide_hint(state: SocratesState) -> dict[str, Any]:
    """Provide a hint when student is stuck."""
    tutor = SocratesTutor()

    hint = await tutor.generate_hint(
        topic=state["topic_title"],
        layer=state["current_layer"],
        current_question=state.get("current_question", ""),
        student_answer=state.get("user_response", ""),
        knowledge_context=state.get("knowledge_context", ""),
    )

    return {
        "hint_count": state.get("hint_count", 0) + 1,
        "messages": [{"role": "assistant", "content": f"💡 提示：{hint}"}],
    }


async def next_layer(state: SocratesState) -> dict[str, Any]:
    """Move to the next layer."""
    new_layer = state["current_layer"] + 1

    layer_names = {
        1: "概念定义层",
        2: "对比辨析层",
        3: "工程边界层",
        4: "批判反思层",
    }

    layer_name = layer_names.get(new_layer, f"第{new_layer}层")

    return {
        "current_layer": new_layer,
        "question_count": 0,
        "hint_count": 0,
        "messages": [{"role": "assistant", "content": f"很好！进入下一层：{layer_name}"}],
    }


async def generate_report(state: SocratesState) -> dict[str, Any]:
    """Generate final evaluation report."""
    generator = EvaluationReportGenerator()

    # Convert weakness_log to WeaknessEntry objects
    from lumina.schema import WeaknessEntry, Severity
    weakness_entries = []
    for w in state.get("weakness_log", []):
        weakness_entries.append(WeaknessEntry(
            topic_id=state.get("topic_id", ""),
            topic_title=state.get("topic_title", ""),
            gap=w.get("gap", ""),
            layer=w.get("layer", 1),
            severity=Severity(w.get("severity", "medium")),
            score=5.0,
        ))

    result = generator.generate_report(
        topic_id=state.get("topic_id", ""),
        topic_title=state.get("topic_title", ""),
        layer_scores=state.get("layer_scores", []),
        conversation_history=state.get("messages", []),
        weakness_entries=weakness_entries,
        hint_count=state.get("hint_count", 0),
    )

    # Save report
    report_path = generator.save_report(result)

    # Generate markdown
    report_md = generator.to_markdown(result)

    return {
        "evaluation_result": {
            "overall_score": result.overall_score,
            "report_path": str(report_path),
            "report_content": report_md,
        },
        "messages": [{"role": "assistant", "content": f"\n\n{report_md}\n\n报告已保存到：{report_path}"}],
    }
