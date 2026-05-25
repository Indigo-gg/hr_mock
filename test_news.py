"""Test script for News module end-to-end flow."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


async def test_arxiv_source():
    """Test arXiv data source."""
    from lumina.news.sources.arxiv import ArxivSource

    print("\n=== Testing arXiv Source ===")
    source = ArxivSource()

    articles = await source.fetch(max_results=3)

    print(f"Fetched {len(articles)} articles")
    for i, article in enumerate(articles, 1):
        print(f"\n{i}. {article.title[:60]}...")
        print(f"   URL: {article.url}")
        print(f"   Abstract: {article.abstract[:100]}...")

    return articles


async def test_interest_filter(articles):
    """Test interest filter."""
    from lumina.news.filters.interest_filter import InterestFilter

    print("\n=== Testing Interest Filter ===")
    filter_obj = InterestFilter()

    filtered = await filter_obj.filter_articles(articles, top_k=2)

    print(f"Filtered: {len(filtered)} articles")
    for item in filtered:
        article = item["article"]
        score = item["relevance_score"]
        reason = item["match_reason"]
        print(f"\n- {article.title[:50]}...")
        print(f"  Score: {score:.1f}, Reason: {reason[:50]}...")

    return filtered


async def test_debate(filtered_articles):
    """Test debate agents."""
    from lumina.news.debate.advocate import AdvocateAgent
    from lumina.news.debate.critic import CriticAgent
    from lumina.news.debate.synthesizer import SynthesizerAgent

    print("\n=== Testing Debate Agents ===")

    advocate = AdvocateAgent()
    critic = CriticAgent()
    synthesizer = SynthesizerAgent()

    debate_results = []

    for item in filtered_articles[:1]:  # Test with 1 article
        article = item["article"]
        print(f"\nDebating: {article.title[:50]}...")

        # Advocate argues
        advocate_arg = await advocate.argue(
            title=article.title,
            abstract=article.abstract,
        )
        print(f"Advocate: {advocate_arg[:80]}...")

        # Critic critiques
        critic_arg = await critic.critique(
            title=article.title,
            abstract=article.abstract,
            advocate_argument=advocate_arg,
        )
        print(f"Critic: {critic_arg[:80]}...")

        # Synthesize
        result = await synthesizer.synthesize(
            title=article.title,
            abstract=article.abstract,
            advocate_argument=advocate_arg,
            critic_argument=critic_arg,
        )
        result.url = article.url
        debate_results.append(result)

        print(f"Synthesis: {result.synthesis[:80]}...")
        print(f"Confidence: {result.confidence_score:.2f}")
        print(f"Claims: {len(result.key_claims)}")

    return debate_results


async def test_briefing(debate_results):
    """Test DailyBrief generation."""
    from lumina.news.briefing import DailyBriefGenerator

    print("\n=== Testing DailyBrief Generation ===")
    generator = DailyBriefGenerator()

    brief_path = await generator.generate(debate_results)
    print(f"Brief saved to: {brief_path}")

    # Read and display
    content = brief_path.read_text(encoding="utf-8")
    print(f"\nBrief content (first 500 chars):\n{content[:500]}...")

    return brief_path


async def main():
    """Run full News module test."""
    print("Lumina-Scholar News Module Test")
    print("=" * 50)

    try:
        # Step 1: Fetch from arXiv
        articles = await test_arxiv_source()
        if not articles:
            print("No articles fetched, stopping.")
            return

        # Step 2: Filter by interest
        filtered = await test_interest_filter(articles)
        if not filtered:
            print("No articles passed filter, stopping.")
            return

        # Step 3: Debate
        debate_results = await test_debate(filtered)
        if not debate_results:
            print("No debate results, stopping.")
            return

        # Step 4: Generate brief
        brief_path = await test_briefing(debate_results)

        print("\n" + "=" * 50)
        print("News module test completed successfully!")
        print(f"Brief file: {brief_path}")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
