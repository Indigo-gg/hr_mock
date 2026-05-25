"""Test script for Phase 5 - Closed-loop integration."""

import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))


async def test_daily_brief_ingestion():
    """Test DailyBrief auto-ingestion to knowledge base."""
    from lumina.cartographer.intake import IntakeProcessor
    from lumina.news.debate.synthesizer import DebateResult

    print("\n=== Testing DailyBrief Ingestion ===")

    # Create sample debate result
    debate_result = DebateResult(
        title="Test Paper: RAG System Optimization",
        url="https://arxiv.org/abs/2401.00001",
        advocate_argument="This paper presents a novel approach to RAG system optimization...",
        critic_argument="The paper lacks sufficient experimental validation...",
        synthesis="A balanced view: the paper offers innovative ideas but needs more validation.",
        confidence_score=0.75,
        key_claims=[
            {"claim": "Novel retrieval ranking algorithm"},
            {"claim": "Improved context window utilization"},
        ],
    )

    processor = IntakeProcessor()
    files = await processor.process_daily_brief([debate_result])

    print(f"Created {len(files)} knowledge files:")
    for f in files:
        print(f"  - {f}")

    # Read and display the created file
    if files:
        content = files[0].read_text(encoding="utf-8")
        print(f"\nContent preview:\n{content[:500]}...")

    return files


async def test_user_note():
    """Test user note entry."""
    from lumina.cartographer.intake import IntakeProcessor

    print("\n=== Testing User Note Entry ===")

    note_text = """## 面试经验：RAG 系统设计

今天面试被问到 RAG 系统设计，记录一下关键点：

1. 向量检索 vs BM25 混合检索
2. Chunk 策略：固定长度 vs 语义分割
3. Reranking 的重要性
4. 上下文窗口管理

### 待深入学习

- HyDE (Hypothetical Document Embeddings)
- Multi-hop RAG
- Self-RAG"""

    processor = IntakeProcessor()
    file_path = await processor.process_user_note(
        note_text=note_text,
        tags=["RAG", "面试", "系统设计"],
    )

    print(f"Created note: {file_path}")

    # Read and display
    content = file_path.read_text(encoding="utf-8")
    print(f"\nContent preview:\n{content[:500]}...")

    return file_path


async def test_knowledge_store():
    """Test knowledge store operations."""
    from lumina.knowledge.store import KnowledgeStore

    print("\n=== Testing Knowledge Store ===")

    store = KnowledgeStore()

    # List topics
    topics = store.list_topics()
    print(f"Total topics: {len(topics)}")

    # Search by tags
    rag_topics = store.find_by_tags(["RAG"])
    print(f"RAG-related topics: {len(rag_topics)}")

    return topics


async def main():
    """Run Phase 5 tests."""
    print("Lumina-Scholar Phase 5 Tests")
    print("=" * 50)

    try:
        # Test 1: DailyBrief ingestion
        await test_daily_brief_ingestion()

        # Test 2: User note
        await test_user_note()

        # Test 3: Knowledge store
        await test_knowledge_store()

        print("\n" + "=" * 50)
        print("Phase 5 tests completed successfully!")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
