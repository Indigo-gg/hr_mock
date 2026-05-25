"""Main CLI application for Lumina-Scholar."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from lumina import __version__
from lumina.config import get_settings_cached

console = Console()


def show_banner() -> None:
    """Show the Lumina-Scholar banner."""
    banner = Text()
    banner.append("Lumina-Scholar", style="bold cyan")
    banner.append(f" v{__version__}", style="dim")
    banner.append("\n\n")
    banner.append("Your AI lifelong learning companion", style="italic")
    banner.append("\n")
    banner.append("— not giving answers, only giving direction.", style="dim yellow")

    console.print(Panel(banner, border_style="blue"))


def show_help() -> None:
    """Show help information."""
    help_text = """
[bold]Usage:[/bold]
  lumina [command] [options]

[bold]Commands:[/bold]
  [cyan]socrates[/cyan]     Start a Socratic self-test session
  [cyan]news[/cyan]         Fetch and process latest news
  [cyan]kb[/cyan]           Knowledge base operations
  [cyan]note[/cyan]         Quick note management
  [cyan]version[/cyan]      Show version information
  [cyan]help[/cyan]         Show this help message

[bold]Examples:[/bold]
  lumina socrates start          Start a self-test session
  lumina news fetch              Fetch latest news
  lumina kb search "query"       Search knowledge base
  lumina note add "my note"      Add a quick note
"""
    console.print(help_text)


def cmd_version() -> None:
    """Show version information."""
    console.print(f"Lumina-Scholar [bold cyan]{__version__}[/bold cyan]")


def cmd_note(args: list[str]) -> int:
    """Handle note command.

    Args:
        args: Subcommand arguments

    Returns:
        Exit code
    """
    if not args:
        console.print("[yellow]Usage: lumina note add \"your note\"[/yellow]")
        return 1

    subcmd = args[0]

    if subcmd == "add":
        if len(args) < 2:
            console.print("[red]Please provide note content[/red]")
            return 1

        note_text = " ".join(args[1:])
        tags = []

        # Extract tags from --tag option
        if "--tag" in args:
            tag_idx = args.index("--tag")
            if tag_idx + 1 < len(args):
                tags = [t.strip() for t in args[tag_idx + 1].split(",")]
                # Remove tag option from note text
                note_text = " ".join(args[1:tag_idx])

        try:
            from lumina.cartographer.intake import IntakeProcessor
            processor = IntakeProcessor()
            file_path = asyncio.run(processor.process_user_note(
                note_text=note_text,
                tags=tags if tags else None,
            ))
            console.print(f"[green]Note saved to: {file_path}[/green]")
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return 1
    elif subcmd == "help":
        console.print("""
[bold]Note 命令:[/bold]

  [cyan]lumina note add "内容"[/cyan]                添加笔记
  [cyan]lumina note add "内容" --tag tag1,tag2[/cyan]  添加带标签的笔记
  [cyan]lumina note help[/cyan]                       显示此帮助
""")
    else:
        console.print(f"[red]Unknown note subcommand: {subcmd}[/red]")
        return 1

    return 0


def cmd_news(args: list[str]) -> int:
    """Handle news command.

    Args:
        args: Subcommand arguments

    Returns:
        Exit code
    """
    if not args:
        console.print("[yellow]Usage: lumina news fetch[/yellow]")
        return 1

    subcmd = args[0]

    if subcmd == "fetch":
        try:
            from lumina.news.briefing import DailyBriefGenerator
            from lumina.news.debate.advocate import AdvocateAgent
            from lumina.news.debate.critic import CriticAgent
            from lumina.news.debate.synthesizer import SynthesizerAgent
            from lumina.news.filters.interest_filter import InterestFilter
            from lumina.news.sources.arxiv import ArxivSource

            async def fetch_news():
                console.print("[cyan]Fetching news from arXiv...[/cyan]")

                # Fetch articles
                source = ArxivSource()
                articles = await source.fetch(max_results=10)
                console.print(f"Found {len(articles)} articles")

                # Filter by interest
                console.print("[cyan]Filtering by interest...[/cyan]")
                filter_obj = InterestFilter()
                filtered = await filter_obj.filter_articles(articles, top_k=3)
                console.print(f"Filtered to {len(filtered)} articles")

                if not filtered:
                    console.print("[yellow]No relevant articles found[/yellow]")
                    return

                # Debate
                console.print("[cyan]Running debate...[/cyan]")
                advocate = AdvocateAgent()
                critic = CriticAgent()
                synthesizer = SynthesizerAgent()

                debate_results = []
                for item in filtered:
                    article = item["article"]
                    console.print(f"  Processing: {article.title[:50]}...")

                    adv_arg = await advocate.argue(
                        title=article.title,
                        abstract=article.abstract,
                    )
                    crit_arg = await critic.critique(
                        title=article.title,
                        abstract=article.abstract,
                        advocate_argument=adv_arg,
                    )
                    result = await synthesizer.synthesize(
                        title=article.title,
                        abstract=article.abstract,
                        advocate_argument=adv_arg,
                        critic_argument=crit_arg,
                    )
                    result.url = article.url
                    debate_results.append(result)

                # Generate brief
                console.print("[cyan]Generating daily brief...[/cyan]")
                generator = DailyBriefGenerator()
                brief_path = await generator.generate(debate_results)
                console.print(f"[green]Brief saved to: {brief_path}[/green]")

                # Auto-ingest to knowledge base
                from lumina.cartographer.intake import IntakeProcessor
                intake = IntakeProcessor()
                kb_files = await intake.process_daily_brief(debate_results)
                console.print(f"[green]Ingested {len(kb_files)} articles to knowledge base[/green]")

            asyncio.run(fetch_news())
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return 1
    elif subcmd == "help":
        console.print("""
[bold]News 命令:[/bold]

  [cyan]lumina news fetch[/cyan]    Fetch and process latest news
  [cyan]lumina news help[/cyan]     Show this help
""")
    else:
        console.print(f"[red]Unknown news subcommand: {subcmd}[/red]")
        return 1

    return 0


def cmd_kb(args: list[str]) -> int:
    """Handle knowledge base command.

    Args:
        args: Subcommand arguments

    Returns:
        Exit code
    """
    if not args:
        console.print("[yellow]Usage: lumina kb [list|search|stats][/yellow]")
        return 1

    subcmd = args[0]
    settings = get_settings_cached()

    try:
        from lumina.knowledge.store import KnowledgeStore
        store = KnowledgeStore(base_dir=Path(settings.app.knowledge_base_dir))

        if subcmd == "list":
            topics = store.list_topics()
            if not topics:
                console.print("[yellow]No topics found[/yellow]")
                return 0

            table = Table(title="Knowledge Base Topics")
            table.add_column("ID", style="cyan")
            table.add_column("Title", style="green")
            table.add_column("Tags", style="yellow")
            table.add_column("Source", style="dim")

            for topic_path in topics[:20]:  # Show first 20
                data = store.read_file(topic_path)
                fm = data["frontmatter"]
                table.add_row(
                    fm.get("id", ""),
                    fm.get("title", "")[:40],
                    ", ".join(fm.get("tags", [])[:3]),
                    fm.get("source", ""),
                )

            console.print(table)

        elif subcmd == "search":
            if len(args) < 2:
                console.print("[red]Please provide search query[/red]")
                return 1

            query = " ".join(args[1:])
            topics = store.list_topics()
            results = []

            for topic_path in topics:
                data = store.read_file(topic_path)
                title = data["frontmatter"].get("title", "")
                content = data["content"]
                if query.lower() in title.lower() or query.lower() in content.lower():
                    results.append((topic_path, data))

            if not results:
                console.print(f"[yellow]No results found for: {query}[/yellow]")
                return 0

            console.print(f"[green]Found {len(results)} results:[/green]")
            for path, data in results[:10]:
                title = data["frontmatter"].get("title", "")
                console.print(f"  - {title} ({path.name})")

        elif subcmd == "stats":
            topics = store.list_topics()
            console.print(f"[cyan]Total topics: {len(topics)}[/cyan]")

            # Count by source
            sources = {}
            for topic_path in topics:
                data = store.read_file(topic_path)
                source = data["frontmatter"].get("source", "unknown")
                sources[source] = sources.get(source, 0) + 1

            table = Table(title="Knowledge Base Statistics")
            table.add_column("Source", style="cyan")
            table.add_column("Count", style="green")

            for source, count in sources.items():
                table.add_row(source, str(count))

            console.print(table)

        elif subcmd == "help":
            console.print("""
[bold]Knowledge Base 命令:[/bold]

  [cyan]lumina kb list[/cyan]              列出所有主题
  [cyan]lumina kb search "query"[/cyan]     搜索知识库
  [cyan]lumina kb stats[/cyan]             显示统计信息
  [cyan]lumina kb help[/cyan]              显示此帮助
""")
        else:
            console.print(f"[red]Unknown kb subcommand: {subcmd}[/red]")
            return 1

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        return 1

    return 0


def cmd_socrates(args: list[str]) -> int:
    """Handle Socrates command.

    Args:
        args: Subcommand arguments

    Returns:
        Exit code
    """
    if not args or args[0] == "start":
        # Start a new session
        topic = args[1] if len(args) > 1 else None
        try:
            from lumina.socrates.cli import run_socrates_session
            asyncio.run(run_socrates_session(topic))
        except KeyboardInterrupt:
            console.print("\n[yellow]会话已中断[/yellow]")
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            return 1
    elif args[0] == "help":
        console.print("""
[bold]Socrates 命令:[/bold]

  [cyan]lumina socrates start[/cyan]              开始新的自测会话
  [cyan]lumina socrates start "主题"[/cyan]        指定主题开始自测
  [cyan]lumina socrates help[/cyan]               显示此帮助
""")
    else:
        console.print(f"[red]未知的 socrates 子命令: {args[0]}[/red]")
        return 1

    return 0


def main(args: list[str] | None = None) -> int:
    """Main entry point for the CLI.

    Args:
        args: Command line arguments. If None, uses sys.argv[1:].

    Returns:
        Exit code (0 for success)
    """
    if args is None:
        args = sys.argv[1:]

    show_banner()

    if not args:
        show_help()
        return 0

    command = args[0]

    if command == "version":
        cmd_version()
    elif command == "help":
        show_help()
    elif command == "socrates":
        return cmd_socrates(args[1:])
    elif command == "news":
        return cmd_news(args[1:])
    elif command in ("kb", "knowledge"):
        return cmd_kb(args[1:])
    elif command == "note":
        return cmd_note(args[1:])
    else:
        console.print(f"[red]Unknown command: {command}[/red]")
        show_help()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
