"""Vector index for knowledge base using ChromaDB."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings


class VectorIndex:
    """Manages vector embeddings for knowledge base using ChromaDB."""

    def __init__(
        self,
        persist_dir: Path | None = None,
        collection_name: str = "knowledge_base",
    ) -> None:
        self._persist_dir = persist_dir or Path("data/chromadb")
        self._collection_name = collection_name
        self._client = None
        self._collection = None

    @property
    def client(self) -> chromadb.ClientAPI:
        """Lazy initialize ChromaDB client."""
        if self._client is None:
            self._persist_dir.mkdir(parents=True, exist_ok=True)
            self._client = chromadb.PersistentClient(
                path=str(self._persist_dir),
                settings=Settings(anonymized_telemetry=False),
            )
        return self._client

    @property
    def collection(self) -> chromadb.Collection:
        """Lazy initialize collection."""
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=self._collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def add_document(
        self,
        doc_id: str,
        text: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """Add a document to the vector index.

        Args:
            doc_id: Unique document identifier
            text: Text content to index
            metadata: Optional metadata
        """
        self.collection.upsert(
            ids=[doc_id],
            documents=[text],
            metadatas=[metadata or {}],
        )

    def add_documents(
        self,
        doc_ids: list[str],
        texts: list[str],
        metadatas: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add multiple documents to the vector index.

        Args:
            doc_ids: List of document IDs
            texts: List of text contents
            metadatas: Optional list of metadata dicts
        """
        self.collection.upsert(
            ids=doc_ids,
            documents=texts,
            metadatas=metadatas,
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
        filter_metadata: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """Search for similar documents.

        Args:
            query: Search query text
            top_k: Number of results to return
            filter_metadata: Optional metadata filter

        Returns:
            List of result dicts with id, text, metadata, distance
        """
        kwargs: dict[str, Any] = {
            "query_texts": [query],
            "n_results": top_k,
        }
        if filter_metadata:
            kwargs["where"] = filter_metadata

        results = self.collection.query(**kwargs)

        # Format results
        formatted = []
        if results["ids"] and results["ids"][0]:
            for i in range(len(results["ids"][0])):
                formatted.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i] if results["documents"] else "",
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0,
                })

        return formatted

    def delete_document(self, doc_id: str) -> None:
        """Delete a document from the index.

        Args:
            doc_id: Document ID to delete
        """
        self.collection.delete(ids=[doc_id])

    def get_document(self, doc_id: str) -> dict[str, Any] | None:
        """Get a document by ID.

        Args:
            doc_id: Document ID

        Returns:
            Document dict or None if not found
        """
        results = self.collection.get(ids=[doc_id])

        if results["ids"]:
            return {
                "id": results["ids"][0],
                "text": results["documents"][0] if results["documents"] else "",
                "metadata": results["metadatas"][0] if results["metadatas"] else {},
            }
        return None

    def count(self) -> int:
        """Get the number of documents in the index."""
        return self.collection.count()

    def clear(self) -> None:
        """Clear all documents from the collection."""
        # Delete the collection and recreate it
        self.client.delete_collection(self._collection_name)
        self._collection = None
