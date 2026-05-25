"""Socrates state definition for LangGraph."""

from __future__ import annotations

from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph import add_messages


class SocratesState(TypedDict):
    """State schema for Socrates self-test session."""

    # ---- Session context ----
    topic_id: str                          # Current topic ID
    topic_title: str                       # Topic title
    knowledge_context: str                 # Retrieved knowledge from knowledge base

    # ---- Layer control ----
    current_layer: int                     # Current layer (1=surface, 2=mechanism, 3=application, 4=critical)
    max_layers: int                        # Max layers for this session (default 3)
    question_count: int                    # Questions asked in current layer
    max_questions_per_layer: int           # Max questions per layer (default 5)

    # ---- Conversation history ----
    messages: Annotated[list[dict[str, Any]], add_messages]  # LangGraph messages
    current_question: str                  # Current question being asked
    user_response: str                     # User's current response

    # ---- Evaluation state ----
    layer_scores: list[dict[str, Any]]     # Scores per layer [{layer, score, feedback}]
    weakness_log: list[dict[str, Any]]     # Discovered weaknesses [{topic, gap, severity}]
    hint_count: int                        # Hints given in current layer
    max_hints_per_layer: int               # Max hints per layer (default 2)

    # ---- Routing decision ----
    route_decision: Literal[
        "follow_up",    # Continue questioning (same layer)
        "hint",         # Give a hint
        "next_layer",   # Move to next layer
        "end"           # End session
    ]

    # ---- Output ----
    evaluation_result: dict[str, Any] | None  # Final evaluation result
