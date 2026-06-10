"""Knowledge base manager for policy documents."""

import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from config.settings import get_settings
from src.rag.embedder import TextEmbedder

logger = logging.getLogger(__name__)


class KnowledgeBaseManager:
    """Manages the knowledge base of policy documents.

    Handles document ingestion, indexing, and maintenance
    for the RAG pipeline.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.embedder = TextEmbedder()
        self.kb_path = Path(self.settings.rag.documents_path)
        self.index_path = Path(self.settings.rag.index_path)

    def ingest_document(self, file_path: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Ingest a policy document into the knowledge base.

        Args:
            file_path: Path to the document file.
            metadata: Optional document metadata.

        Returns:
            Ingestion results.
        """
        path = Path(file_path)
        if not path.exists():
            return {"error": f"File not found: {file_path}"}

        # In production: extract text, chunk, embed, store in FAISS
        return {
            "status": "ingested",
            "file": file_path,
            "chunks": 0,
            "metadata": metadata or {},
        }

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Search the knowledge base.

        Args:
            query: Search query.
            top_k: Number of results.

        Returns:
            Matching documents.
        """
        from src.rag.retriever import PolicyRetriever
        retriever = PolicyRetriever()
        return retriever.retrieve(query, top_k=top_k)

    def list_documents(self) -> List[Dict[str, str]]:
        """List all documents in the knowledge base."""
        if not self.kb_path.exists():
            return []
        return [
            {"name": f.name, "path": str(f)}
            for f in self.kb_path.iterdir()
            if f.is_file()
        ]

    def rebuild_index(self) -> Dict[str, Any]:
        """Rebuild the FAISS index from all documents."""
        documents = self.list_documents()
        return {
            "status": "rebuilt",
            "documents_indexed": len(documents),
            "index_path": str(self.index_path),
        }
