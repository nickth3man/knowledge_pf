"""Fetch and normalize synthetic source content."""
from __future__ import annotations

from typing import Union

from ..domain import DocumentPayload, SourceDescriptor

from .time import utc_now


def _ensure_descriptor(source: Union[SourceDescriptor, str]) -> SourceDescriptor:
    if isinstance(source, dict):
        return source
    return {
        "url": source,
        "title": source.split("/")[-1] or source,
        "snippet": "",
        "keywords": [],
    }

def fetch_source_content(source: Union[SourceDescriptor, str]) -> DocumentPayload:
    """Return a normalized representation of the source content."""
    descriptor = _ensure_descriptor(source)
    keywords = descriptor.get("keywords") or []
    base_title = descriptor.get("title", descriptor.get("url", "source"))
    body_parts = [
        f"{base_title} expands on {keyword}." for keyword in keywords
    ] or [f"{base_title} provides background context."]
    text = " ".join(body_parts)

    metadata = {
        "url": descriptor.get("url", ""),
        "title": base_title,
        "retrieved_at": utc_now(),
    }
    if descriptor.get("published_at"):
        metadata["published_at"] = descriptor["published_at"]

    return {
        "text": text,
        "metadata": metadata,
    }


if __name__ == "__main__":
    sample = {
        "url": "https://example.org/topic/1",
        "title": "Sample Source",
        "keywords": ["renewable", "policy"],
    }
    print(fetch_source_content(sample))
