"""Text embedding module for RAG pipeline."""

import logging
from typing import List

from config.settings import get_settings

logger = logging.getLogger(__name__)


class TextEmbedder:
    """Generates text embeddings for document indexing and query encoding."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self.model_name = self.settings.rag.embedding_model
        self._model = None
        self._dimension = 384  # Default for all-MiniLM-L6-v2

    def _load_model(self) -> None:
        """Lazy-load the embedding model."""
        if self._model is None:
            logger.info("Loading embedding model: %s", self.model_name)
            # In production: load sentence-transformers model
            self._model = True  # Placeholder

    def embed(self, text: str) -> List[float]:
        """Generate embedding for a single text.

        Args:
            text: Input text to embed.

        Returns:
            Embedding vector as list of floats.
        """
        self._load_model()
        # In production: use actual embedding model
        return [0.0] * self._dimension

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts.

        Args:
            texts: List of input texts.

        Returns:
            List of embedding vectors.
        """
        return [self.embed(t) for t in texts]
