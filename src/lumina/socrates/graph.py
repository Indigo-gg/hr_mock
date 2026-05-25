"""Socrates LangGraph state machine definition."""

from __future__ import annotations

from typing import Literal

from langgraph.graph import END, START, StateGraph

from lumina.socrates.nodes import (
    ask_question,
    evaluate_answer,
    generate_report,
    next_layer,
    provide_hint,
    select_topic,
)
from lumina.socrates.state import SocratesState


def route_after_eval(state: SocratesState) -> Literal["ask_question", "provide_hint", "next_layer", "generate_report"]:
    """Route after evaluation based on Observer's decision."""
    route = state.get("route_decision", "follow_up")
    current_layer = state.get("current_layer", 1)
    max_layers = state.get("max_layers", 3)
    question_count = state.get("question_count", 0)
    max_questions = state.get("max_questions_per_layer", 5)

    # Check if we should end
    if route == "end":
        return "generate_report"

    # Check if we've reached max layers
    if route == "next_layer" and current_layer >= max_layers:
        return "generate_report"

    # Check if we've exceeded max questions for this layer
    if question_count >= max_questions:
        if current_layer >= max_layers:
            return "generate_report"
        return "next_layer"

    # Route based on evaluation
    if route == "hint":
        return "provide_hint"
    elif route == "next_layer":
        return "next_layer"
    else:  # follow_up
        return "ask_question"


def create_socrates_graph() -> StateGraph:
    """Create the Socrates state graph.

    Flow:
    1. select_topic - Initialize and select topic
    2. ask_question - Generate Socratic question
    3. [wait for user input - handled by CLI]
    4. evaluate_answer - Observer evaluates answer
    5. Route decision:
       - ask_question: Continue with follow-up question
       - provide_hint: Give hint, then ask again
       - next_layer: Move to deeper layer
       - generate_report: End session and generate report
    """
    # Create graph
    graph = StateGraph(SocratesState)

    # Add nodes
    graph.add_node("select_topic", select_topic)
    graph.add_node("ask_question", ask_question)
    graph.add_node("evaluate_answer", evaluate_answer)
    graph.add_node("provide_hint", provide_hint)
    graph.add_node("next_layer", next_layer)
    graph.add_node("generate_report", generate_report)

    # Add edges
    graph.add_edge(START, "select_topic")
    graph.add_edge("select_topic", "ask_question")

    # After asking a question, we wait for user input (handled externally)
    # The CLI will call evaluate_answer after getting user input
    graph.add_edge("ask_question", END)

    # After evaluation, route based on decision
    graph.add_conditional_edges(
        "evaluate_answer",
        route_after_eval,
        {
            "ask_question": "ask_question",
            "provide_hint": "provide_hint",
            "next_layer": "next_layer",
            "generate_report": "generate_report",
        },
    )

    # After hint, ask another question
    graph.add_edge("provide_hint", "ask_question")

    # After moving to next layer, ask a question
    graph.add_edge("next_layer", "ask_question")

    # After report, end
    graph.add_edge("generate_report", END)

    return graph


def compile_socrates_graph():
    """Compile the Socrates graph for execution."""
    graph = create_socrates_graph()
    return graph.compile()
