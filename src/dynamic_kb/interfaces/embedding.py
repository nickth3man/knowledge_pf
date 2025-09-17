"""Embedding service interface definition."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Protocol


class EmbeddingService(Protocol):
    """Protocol for embedding service implementations."""

    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generate embeddings for text.

        Args:
            text: The text to embed

        Returns:
            The embedding vector
        """
        ...

    @abstractmethod
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        ...


class EmbeddingConfig:
    """Configuration for embedding services."""

    def __init__(
        self,
        model: str = "text-embedding-ada-002",
        dimensions: int = 1536,
        timeout: int = 30,
    ):
        self.model = model
        self.dimensions = dimensions
        self.timeout = timeout


__all__ = ["EmbeddingService", "EmbeddingConfig"]

