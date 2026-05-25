"""LangGraph demo to verify installation."""

from __future__ import annotations

from typing import Annotated, Any, Literal, TypedDict

from langgraph.graph import END, START, StateGraph, add_messages


# Simple demo state
class DemoState(TypedDict):
    """Demo state for testing LangGraph."""
    messages: Annotated[list[dict[str, Any]], add_messages]
    current_step: str
    counter: int


def step_a(state: DemoState) -> dict[str, Any]:
    """First step."""
    print("Executing Step A")
    return {
        "current_step": "A",
        "counter": state.get("counter", 0) + 1,
        "messages": [{"role": "assistant", "content": "Step A completed"}],
    }


def step_b(state: DemoState) -> dict[str, Any]:
    """Second step."""
    print("Executing Step B")
    return {
        "current_step": "B",
        "counter": state.get("counter", 0) + 1,
        "messages": [{"role": "assistant", "content": "Step B completed"}],
    }


def should_continue(state: DemoState) -> Literal["step_b", "end"]:
    """Conditional routing."""
    if state.get("counter", 0) < 3:
        return "step_b"
    return "end"


def create_demo_graph() -> StateGraph:
    """Create a simple demo graph."""
    # Create graph
    graph = StateGraph(DemoState)

    # Add nodes
    graph.add_node("step_a", step_a)
    graph.add_node("step_b", step_b)

    # Add edges
    graph.add_edge(START, "step_a")
    graph.add_conditional_edges(
        "step_a",
        should_continue,
        {
            "step_b": "step_b",
            "end": END,
        },
    )
    graph.add_edge("step_b", "step_a")

    return graph


def run_demo() -> None:
    """Run the demo graph."""
    print("=== Lumina-Scholar LangGraph Demo ===\n")

    # Create and compile graph
    graph = create_demo_graph()
    app = graph.compile()

    # Run with initial state
    result = app.invoke({
        "messages": [{"role": "user", "content": "Start demo"}],
        "current_step": "",
        "counter": 0,
    })

    print("\n=== Demo Result ===")
    print(f"Final step: {result['current_step']}")
    print(f"Counter: {result['counter']}")
    print(f"Messages: {len(result['messages'])}")
    print("\nDemo completed successfully!")


if __name__ == "__main__":
    run_demo()
