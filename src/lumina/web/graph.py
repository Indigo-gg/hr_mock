"""Knowledge graph visualization."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import networkx as nx
from pyvis.network import Network

from lumina.config import get_settings_cached
from lumina.knowledge.store import KnowledgeStore


class KnowledgeGraphVisualizer:
    """Visualizes knowledge topics and their relationships."""

    def __init__(self, knowledge_store: KnowledgeStore | None = None) -> None:
        settings = get_settings_cached()
        self._store = knowledge_store or KnowledgeStore(
            base_dir=Path(settings.app.knowledge_base_dir)
        )

    def build_graph(self) -> nx.DiGraph:
        """Build a knowledge graph from the knowledge base.

        Returns:
            NetworkX DiGraph
        """
        G = nx.DiGraph()
        topics = self._store.list_topics()

        # Add nodes
        for topic_path in topics:
            data = self._store.read_file(topic_path)
            fm = data["frontmatter"]

            node_id = fm.get("id", topic_path.stem)
            title = fm.get("title", topic_path.stem)
            tags = fm.get("tags", [])
            source = fm.get("source", "unknown")

            G.add_node(
                node_id,
                title=title,
                tags=tags,
                source=source,
                path=str(topic_path),
            )

        # Add edges based on tag similarity
        nodes = list(G.nodes(data=True))
        for i, (node1, data1) in enumerate(nodes):
            for j, (node2, data2) in enumerate(nodes):
                if i >= j:
                    continue

                # Calculate similarity based on shared tags
                tags1 = set(data1.get("tags", []))
                tags2 = set(data2.get("tags", []))

                if tags1 and tags2:
                    intersection = tags1 & tags2
                    union = tags1 | tags2
                    similarity = len(intersection) / len(union) if union else 0

                    if similarity > 0.2:  # Threshold
                        G.add_edge(node1, node2, weight=similarity)

        return G

    def generate_html(
        self,
        output_path: Path | None = None,
        height: str = "600px",
        width: str = "100%",
    ) -> Path:
        """Generate an interactive HTML visualization.

        Args:
            output_path: Output file path
            height: Height of the visualization
            width: Width of the visualization

        Returns:
            Path to the generated HTML file
        """
        G = self.build_graph()

        if output_path is None:
            output_path = Path("knowledge_graph.html")

        # Create pyvis network
        net = Network(
            height=height,
            width=width,
            directed=True,
            notebook=False,
        )

        # Color mapping for sources
        color_map = {
            "news": "#4CAF50",  # Green
            "socrates": "#2196F3",  # Blue
            "manual": "#FF9800",  # Orange
            "unknown": "#9E9E9E",  # Grey
        }

        # Add nodes
        for node, data in G.nodes(data=True):
            source = data.get("source", "unknown")
            color = color_map.get(source, "#9E9E9E")

            net.add_node(
                node,
                label=data.get("title", node)[:30],
                title=f"{data.get('title', '')}\nTags: {', '.join(data.get('tags', []))}",
                color=color,
                size=20,
            )

        # Add edges
        for source, target, data in G.edges(data=True):
            weight = data.get("weight", 0.5)
            net.add_edge(
                source,
                target,
                value=weight,
                title=f"Similarity: {weight:.2f}",
            )

        # Set options
        net.set_options("""
        {
            "nodes": {
                "font": {
                    "size": 12,
                    "face": "Arial"
                }
            },
            "edges": {
                "smooth": {
                    "type": "continuous"
                }
            },
            "physics": {
                "forceAtlas2Based": {
                    "gravitationalConstant": -50,
                    "centralGravity": 0.005,
                    "springLength": 200,
                    "springConstant": 0.08
                },
                "maxVelocity": 50,
                "solver": "forceAtlas2Based",
                "timestep": 0.35,
                "stabilization": {
                    "enabled": true,
                    "iterations": 1000
                }
            }
        }
        """)

        # Save
        net.save_graph(str(output_path))

        return output_path

    def get_stats(self) -> dict[str, Any]:
        """Get graph statistics.

        Returns:
            Dict with graph stats
        """
        G = self.build_graph()

        return {
            "num_nodes": G.number_of_nodes(),
            "num_edges": G.number_of_edges(),
            "density": nx.density(G) if G.number_of_nodes() > 1 else 0,
            "components": nx.number_weakly_connected_components(G),
        }
