"""Credibility assessment service implementation."""

from typing import Dict, List

from ...domain import DocumentPayload, ResearchNote, SourceBundle
from ...infrastructure import LLMClient


class CredibilityService:
    """Service for assessing source credibility and reliability."""

    def __init__(self, llm_client: LLMClient, threshold: float = 0.4):
        """Initialize the credibility service.

        Args:
            llm_client: LLM client for analysis
            threshold: Minimum credibility score to accept sources
        """
        self.llm_client = llm_client
        self.threshold = threshold

    def assess_sources(self, bundles: List[SourceBundle]) -> tuple[List[SourceBundle], List[ResearchNote]]:
        """Assess credibility of multiple sources.

        Args:
            bundles: List of source bundles to assess

        Returns:
            Tuple of (accepted_bundles, research_notes)
        """
        accepted_bundles = []
        research_notes = []

        for bundle in bundles:
            score_info = self._score_source(bundle)

            # Create research note
            descriptor = bundle.get("descriptor", {})
            note = {
                "url": descriptor.get("url"),
                "title": descriptor.get("title"),
                "score": score_info.get("score", 0.0),
                "rationale": score_info.get("rationale", ""),
            }
            research_notes.append(note)

            # Accept source if it meets threshold
            if score_info.get("score", 0.0) >= self.threshold:
                enriched_bundle = dict(bundle)
                enriched_bundle["score"] = score_info.get("score", 0.0)
                enriched_bundle["rationale"] = score_info.get("rationale", "")
                accepted_bundles.append(enriched_bundle)

        return accepted_bundles, research_notes

    def _score_source(self, bundle: SourceBundle) -> Dict[str, any]:
        """Score an individual source for credibility.

        Args:
            bundle: Source bundle to score

        Returns:
            Dict with score and rationale
        """
        document = bundle.get("document", {})
        metadata = document.get("metadata", {})
        text = document.get("text", "")

        # Simple heuristic-based scoring
        score = 0.0
        rationale_parts = []

        # Length check
        text_length = len(text)
        if text_length > 1000:
            score += 0.3
            rationale_parts.append(f"length={text_length}")
        elif text_length > 500:
            score += 0.2
            rationale_parts.append(f"length={text_length}")
        else:
            score += 0.1
            rationale_parts.append(f"length={text_length}")

        # Publication date check (if available)
        published_at = metadata.get("published_at")
        if published_at:
            score += 0.2
            rationale_parts.append("has_publication_date")
        else:
            rationale_parts.append("no_publication_date")

        # Title check
        title = metadata.get("title", "")
        if title and len(title) > 10:
            score += 0.2
            rationale_parts.append("has_detailed_title")
        else:
            rationale_parts.append("minimal_title")

        # Content quality check
        if len(text.split()) > 50:
            score += 0.3
            rationale_parts.append("substantial_content")

        # Ensure score is within bounds
        score = max(0.0, min(1.0, score))

        return {
            "score": score,
            "rationale": ", ".join(rationale_parts)
        }
