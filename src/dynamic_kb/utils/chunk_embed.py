"""Simple text chunking and deterministic embedding."""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List

from ..domain import Embedding, RetrievedChunk


def _hash_embedding(chunk_text: str, metadata: Dict[str, Any]) -> Embedding:
    seed = f"{metadata.get('url', '')}|{chunk_text}".encode("utf-8")
    digest = hashlib.sha1(seed).hexdigest()
    return [int(digest[i:i+8], 16) / 0xFFFFFFFF for i in range(0, 24, 8)]


def chunk_and_embed(
    text: str,
    metadata: Dict[str, Any],
    chunk_size: int = 280,
) -> List[RetrievedChunk]:
    """Split text into chunks and attach lightweight embeddings."""
    if not text.strip():
        return []

    chunks: List[RetrievedChunk] = []
    meta_copy = dict(metadata)

    for start in range(0, len(text), chunk_size):
        chunk_text = text[start : start + chunk_size].strip()
        if not chunk_text:
            continue
        chunks.append(
            {
                "chunk_text": chunk_text,
                "embedding": _hash_embedding(chunk_text, meta_copy),
                "metadata": meta_copy,
            }
        )

    return chunks


if __name__ == "__main__":
    sample = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 5
    print(chunk_and_embed(sample, {"url": "https://example.org"}, chunk_size=60))
