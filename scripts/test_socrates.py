"""Test script for Socrates self-testing module."""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from lumina.socrates.tutor import SocratesTutor
from lumina.socrates.observer import ObserverAgent
from lumina.socrates.evaluator import EvaluationReportGenerator
from lumina.socrates.selector import TopicSelector


async def test_full_flow():
    """Test the full Socrates self-testing flow."""
    print("=" * 60)
    print("Lumina-Scholar Socrates 自测模块测试")
    print("=" * 60)
    print()

    # 1. Topic Selection
    print("1. 测试选题器...")
    selector = TopicSelector()
    topic = selector.select_topic("RAG")
    print(f"   选定主题: {topic.title}")
    print(f"   主题 ID: {topic.id}")
    print()

    # 2. Generate Question
    print("2. 测试问题生成...")
    tutor = SocratesTutor()
    question = await tutor.generate_question(
        topic=topic.title,
        layer=1,
        knowledge_context="RAG (Retrieval-Augmented Generation) 是一种结合检索和生成的架构",
        conversation_history=[],
    )
    print(f"   生成的问题: {question[:100]}...")
    print()

    # 3. Simulate User Answer
    print("3. 模拟用户回答...")
    user_answer = "RAG 是一种检索增强生成技术，它通过检索外部知识库来增强大语言模型的生成能力，减少幻觉问题。"
    print(f"   用户回答: {user_answer}")
    print()

    # 4. Evaluate Answer
    print("4. 测试评估...")
    observer = ObserverAgent()
    evaluation = await observer.evaluate_answer(
        topic=topic.title,
        layer=1,
        question=question,
        student_answer=user_answer,
        standard_answer="RAG 通过检索-生成架构，将外部知识注入 LLM",
        hint_count=0,
        question_count=1,
        max_questions=5,
    )
    print(f"   评估分数: {evaluation.score}/10")
    print(f"   命中概念: {evaluation.hits}")
    print(f"   遗漏概念: {evaluation.misses}")
    print(f"   路由决策: {evaluation.route}")
    print()

    # 5. Generate Report
    print("5. 测试报告生成...")
    generator = EvaluationReportGenerator()
    from lumina.schema import WeaknessEntry, Severity

    result = generator.generate_report(
        topic_id=topic.id,
        topic_title=topic.title,
        layer_scores=[{"layer": 1, "score": evaluation.score, "feedback": evaluation.feedback}],
        conversation_history=[],
        weakness_entries=[
            WeaknessEntry(
                topic_id=topic.id,
                topic_title=topic.title,
                gap=m,
                layer=1,
                severity=Severity.MEDIUM,
                score=evaluation.score,
            )
            for m in evaluation.misses
        ],
    )
    report_md = generator.to_markdown(result)
    print(f"   掌握度: {result.overall_score}/5")
    print(f"   下次复习: {result.recommended_review_date}")
    print()

    # Save report
    report_path = generator.save_report(result)
    print(f"   报告已保存: {report_path}")
    print()

    print("=" * 60)
    print("测试完成!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_full_flow())
