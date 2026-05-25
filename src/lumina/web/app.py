"""Lumina-Scholar Streamlit Web UI."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import streamlit as st

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from lumina.config import get_settings_cached
from lumina.knowledge.store import KnowledgeStore


def get_knowledge_store() -> KnowledgeStore:
    """Get knowledge store instance."""
    settings = get_settings_cached()
    return KnowledgeStore(base_dir=Path(settings.app.knowledge_base_dir))


def page_home():
    """Home page."""
    st.title("Lumina-Scholar")
    st.subheader("Your AI Lifelong Learning Companion")

    st.markdown("""
    Welcome to Lumina-Scholar - an AI-powered learning system that helps you:

    - **Collect**前沿资讯 through debate-style reading
    - **Internalize** knowledge via Socratic self-testing
    - **Systematize**碎片知识 into a structured knowledge base

    Use the sidebar to navigate between features.
    """)

    # Quick stats
    col1, col2, col3 = st.columns(3)

    store = get_knowledge_store()
    topics = store.list_topics()

    with col1:
        st.metric("Knowledge Topics", len(topics))

    with col2:
        # Count topics by source
        sources = {}
        for t in topics:
            data = store.read_file(t)
            src = data["frontmatter"].get("source", "unknown")
            sources[src] = sources.get(src, 0) + 1
        st.metric("From News", sources.get("news", 0))

    with col3:
        st.metric("Manual Notes", sources.get("manual", 0))


def page_socrates():
    """Socrates self-test page."""
    st.title("Socratic Self-Test")
    st.markdown("Test your knowledge through guided questioning.")

    # Topic selection
    topic = st.text_input("Enter a topic to test (or leave empty for auto-selection):")

    if st.button("Start Self-Test", type="primary"):
        if "socrates_session" not in st.session_state:
            st.session_state.socrates_session = {
                "active": True,
                "topic": topic,
                "messages": [],
                "current_layer": 1,
            }

        st.info("Self-test session started! (Full implementation requires CLI interaction)")

        # Show sample interaction
        st.markdown("""
        ### How it works:

        1. **Layer 1 - Surface Understanding**: Basic concept questions
        2. **Layer 2 - Mechanism**: Deeper原理 questions
        3. **Layer 3 - Application**: Practical边界 questions
        4. **Layer 4 - Critical**: Critical反思 questions

        Use `lumina socrates start` in CLI for full interactive experience.
        """)


def page_news():
    """News and DailyBrief page."""
    st.title("Latest News & Daily Briefs")
    st.markdown("前沿资讯 with debate-style analysis.")

    # Show recent briefs
    settings = get_settings_cached()
    briefs_dir = Path(settings.app.knowledge_base_dir) / "daily_briefs"

    if briefs_dir.exists():
        brief_files = sorted(briefs_dir.glob("*.md"), reverse=True)

        if brief_files:
            for brief_file in brief_files[:5]:
                with st.expander(f"📰 {brief_file.stem}"):
                    content = brief_file.read_text(encoding="utf-8")
                    st.markdown(content)
        else:
            st.info("No briefs yet. Run `lumina news fetch` to generate one.")
    else:
        st.info("No briefs directory found.")


def page_knowledge():
    """Knowledge base browser."""
    st.title("Knowledge Base")
    st.markdown("Browse and search your knowledge topics.")

    store = get_knowledge_store()

    # Search
    search_query = st.text_input("Search topics:")

    # List topics
    topics = store.list_topics()

    if search_query:
        filtered_topics = []
        for t in topics:
            data = store.read_file(t)
            title = data["frontmatter"].get("title", "")
            content = data["content"]
            if search_query.lower() in title.lower() or search_query.lower() in content.lower():
                filtered_topics.append(t)
        topics = filtered_topics

    # Display topics
    if topics:
        for topic_path in topics[:20]:
            data = store.read_file(topic_path)
            fm = data["frontmatter"]

            with st.expander(f"📚 {fm.get('title', topic_path.stem)}"):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.markdown(data["content"][:500] + "..." if len(data["content"]) > 500 else data["content"])

                with col2:
                    st.write("**Tags:**", ", ".join(fm.get("tags", [])))
                    st.write("**Source:**", fm.get("source", ""))
                    st.write("**Created:**", fm.get("created_at", "")[:10])
    else:
        st.info("No topics found.")


def page_dashboard():
    """Learning dashboard."""
    st.title("Learning Dashboard")
    st.markdown("Track your learning progress.")

    store = get_knowledge_store()
    topics = store.list_topics()

    # Statistics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Topics", len(topics))

    # Count by source
    sources = {}
    for t in topics:
        data = store.read_file(t)
        src = data["frontmatter"].get("source", "unknown")
        sources[src] = sources.get(src, 0) + 1

    with col2:
        st.metric("From News", sources.get("news", 0))

    with col3:
        st.metric("From Socrates", sources.get("socrates", 0))

    with col4:
        st.metric("Manual Notes", sources.get("manual", 0))

    # Knowledge Graph
    st.subheader("Knowledge Graph")

    try:
        from lumina.web.graph import KnowledgeGraphVisualizer
        visualizer = KnowledgeGraphVisualizer(store)
        graph_stats = visualizer.get_stats()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Connections", graph_stats["num_edges"])
        with col2:
            st.metric("Density", f"{graph_stats['density']:.2%}")
        with col3:
            st.metric("Components", graph_stats["components"])

        # Generate and display graph
        if st.button("Generate Interactive Graph"):
            with st.spinner("Generating graph..."):
                html_path = visualizer.generate_html()
                st.success(f"Graph saved to: {html_path}")

                # Read and display the HTML
                html_content = html_path.read_text(encoding="utf-8")
                st.components.v1.html(html_content, height=600, scrolling=True)
    except Exception as e:
        st.warning(f"Could not load graph visualization: {e}")

    # Recent activity
    st.subheader("Recent Activity")

    if topics:
        for topic_path in topics[:10]:
            data = store.read_file(topic_path)
            fm = data["frontmatter"]
            st.write(f"- **{fm.get('title', '')}** ({fm.get('source', '')}) - {fm.get('created_at', '')[:10]}")


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="Lumina-Scholar",
        page_icon="📚",
        layout="wide",
    )

    # Sidebar navigation
    st.sidebar.title("Lumina-Scholar")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigate",
        ["Home", "Socrates", "News", "Knowledge Base", "Dashboard"],
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown("v0.1.0")

    # Render page
    if page == "Home":
        page_home()
    elif page == "Socrates":
        page_socrates()
    elif page == "News":
        page_news()
    elif page == "Knowledge Base":
        page_knowledge()
    elif page == "Dashboard":
        page_dashboard()


if __name__ == "__main__":
    main()
