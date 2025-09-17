"""Credibility scoring helper for synthetic sources."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict


def score_source(document: Dict[str, Any]) -> Dict[str, Any]:
    """Produce a heuristic credibility score in the range [0, 1]."""
    text = document.get("text", "")
    metadata = document.get("metadata", {})

    length_factor = min(len(text) / 1000.0, 1.0)

    recency_factor = 0.5
    published_at = metadata.get("published_at")
    if published_at:
        try:
            published_dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            age_days = (datetime.now(timezone.utc) - published_dt).days
            recency_factor = max(0.0, 1.0 - min(age_days / 365.0, 1.0))
        except ValueError:
            recency_factor = 0.5

    citation_factor = 0.2 if str(metadata.get("url", "")).startswith("https://") else 0.0

    score = max(0.0, min(length_factor * 0.6 + recency_factor * 0.3 + citation_factor, 1.0))
    rationale = (
        f"length={length_factor:.2f}, recency={recency_factor:.2f}, citation={citation_factor:.2f}"
    )
    return {"score": round(score, 3), "rationale": rationale}


if __name__ == "__main__":
    doc = {"text": "Example content" * 50, "metadata": {"url": "https://example.org"}}
    print(score_source(doc))
