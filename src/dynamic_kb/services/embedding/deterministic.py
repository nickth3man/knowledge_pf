"""Deterministic embedding service implementation."""
from __future__ import annotations

from typing import List

from ...interfaces.embedding import EmbeddingService
from ...utils.chunk_embed import _hash_embedding


class DeterministicEmbeddingService(EmbeddingService):
    """Deterministic embedding service using hash-based embeddings."""

    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for text."""
        return _hash_embedding(text, {"source": "deterministic"})

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        return [self.embed_text(text) for text in texts]


__all__ = ["DeterministicEmbeddingService"]

