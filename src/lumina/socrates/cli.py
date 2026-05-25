"""CLI interface for Socrates self-testing."""

from __future__ import annotations

import asyncio
from typing import Any

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt

from lumina.socrates.graph import compile_socrates_graph
from lumina.socrates.state import SocratesState

console = Console()


class SocratesCLI:
    """Interactive CLI for Socrates self-testing sessions."""

    def __init__(self) -> None:
        self._graph = compile_socrates_graph()
        self._state: SocratesState | None = None

    async def start_session(self, topic: str | None = None) -> None:
        """Start a new Socrates self-test session.

        Args:
            topic: Optional topic to test on
        """
        console.print(Panel(
            "[bold cyan]🏛️ 苏格拉底自测[/bold cyan]\n\n"
            "我会通过提问来检验你的理解程度。\n"
            "我不会直接给你答案，但会引导你自己思考。\n\n"
            "[dim]输入 /end 结束当前话题 | /quit 退出[/dim]",
            border_style="blue",
        ))

        # Initialize state
        initial_state: SocratesState = {
            "messages": [],
            "topic_id": "",
            "topic_title": "",
            "knowledge_context": "",
            "current_layer": 1,
            "max_layers": 3,
            "question_count": 0,
            "max_questions_per_layer": 5,
            "layer_scores": [],
            "weakness_log": [],
            "current_question": "",
            "user_response": "",
            "hint_count": 0,
            "max_hints_per_layer": 2,
            "route_decision": "follow_up",
            "evaluation_result": None,
        }

        # Add topic if specified
        if topic:
            initial_state["messages"] = [{"role": "user", "content": f"/topic {topic}"}]

        # Run the graph
        try:
            await self._run_session(initial_state)
        except KeyboardInterrupt:
            console.print("\n[yellow]会话已中断[/yellow]")

    async def _run_session(self, initial_state: SocratesState) -> None:
        """Run the main session loop.

        Args:
            initial_state: Initial state for the session
        """
        state = initial_state
        config = {"recursion_limit": 100}

        # Start the graph - get first question
        result = await self._graph.ainvoke(state, config=config)
        state.update(result)

        # Print initial messages
        for msg in result.get("messages", []):
            if msg.get("role") == "assistant":
                console.print(f"\n🏛️ {msg.get('content', '')}")

        # Main conversation loop
        while True:
            # Get user input
            user_input = Prompt.ask("\n👤 你的回答")

            # Check for commands
            if user_input.strip().lower() == "/end":
                console.print("[yellow]结束当前话题...[/yellow]")
                state["route_decision"] = "end"
                break
            elif user_input.strip().lower() == "/quit":
                console.print("[yellow]退出自测...[/yellow]")
                return

            # Update state with user response
            state["user_response"] = user_input
            state["messages"] = state.get("messages", []) + [
                {"role": "user", "content": user_input}
            ]

            # Run evaluation
            console.print("[dim]评估中...[/dim]")

            # Run evaluate_answer node
            from lumina.socrates.nodes import evaluate_answer
            eval_result = await evaluate_answer(state)
            state.update(eval_result)

            # Check route decision
            route = state.get("route_decision", "follow_up")

            if route == "end" or (route == "next_layer" and state.get("current_layer", 1) >= state.get("max_layers", 3)):
                # Generate report
                from lumina.socrates.nodes import generate_report
                report_result = await generate_report(state)
                state.update(report_result)

                # Print report
                for msg in report_result.get("messages", []):
                    console.print(Markdown(msg.get("content", "")))
                break

            # Execute the routed action
            if route == "hint":
                from lumina.socrates.nodes import provide_hint
                hint_result = await provide_hint(state)
                state.update(hint_result)
                for msg in hint_result.get("messages", []):
                    console.print(f"\n🏛️ {msg.get('content', '')}")

            elif route == "next_layer":
                from lumina.socrates.nodes import next_layer
                layer_result = await next_layer(state)
                state.update(layer_result)
                for msg in layer_result.get("messages", []):
                    console.print(f"\n🏛️ {msg.get('content', '')}")

            # Generate next question
            from lumina.socrates.nodes import ask_question
            question_result = await ask_question(state)
            state.update(question_result)

            # Print question
            for msg in question_result.get("messages", []):
                if msg.get("role") == "assistant":
                    console.print(f"\n🏛️ {msg.get('content', '')}")

        # Print summary
        self._print_summary(state)

    def _print_summary(self, state: SocratesState) -> None:
        """Print session summary.

        Args:
            state: Final state
        """
        eval_result = state.get("evaluation_result")
        if not eval_result:
            return

        console.print(Panel(
            f"[bold]自测完成！[/bold]\n\n"
            f"主题：{state.get('topic_title', 'Unknown')}\n"
            f"掌握度：{'⭐' * int(eval_result.get('overall_score', 0))}（{eval_result.get('overall_score', 0)}/5）\n"
            f"报告：{eval_result.get('report_path', 'N/A')}",
            border_style="green",
        ))


async def run_socrates_session(topic: str | None = None) -> None:
    """Convenience function to run a Socrates session.

    Args:
        topic: Optional topic to test on
    """
    cli = SocratesCLI()
    await cli.start_session(topic)
