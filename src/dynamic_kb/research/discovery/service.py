"""Source discovery service implementation."""

from typing import Dict, Iterable, List

from ...domain import SourceDescriptor
from ...infrastructure import SearchClient


class DiscoveryService:
    """Service for discovering sources related to a topic."""

    def __init__(self, search_client: SearchClient):
        """Initialize the discovery service.

        Args:
            search_client: Search client for finding sources
        """
        self.search_client = search_client

    def discover_sources(self, topic: str, goals: List[str], limit_per_intent: int = 3) -> List[SourceDescriptor]:
        """Discover sources for a topic with coverage goals.

        Args:
            topic: Main research topic
            goals: Coverage goals to expand the search
            limit_per_intent: Maximum sources per search intent

        Returns:
            List of discovered source descriptors
        """
        # Generate search intents from topic and goals
        intents = self._generate_search_intents(topic, goals)

        # Execute searches for each intent
        all_sources = []
        seen_urls = set()

        for intent in intents:
            sources = self.search_client.search(intent, {"limit": str(limit_per_intent)})

            # Deduplicate by URL
            for source in sources:
                url = source.get("url")
                if url and url not in seen_urls:
                    all_sources.append(source)
                    seen_urls.add(url)

        return all_sources

    def _generate_search_intents(self, topic: str, goals: List[str]) -> List[str]:
        """Generate search intents from topic and goals.

        Args:
            topic: Main research topic
            goals: Coverage goals

        Returns:
            List of search intent strings
        """
        intents = [topic.strip()]

        # Add combinations of topic + goals
        for goal in goals:
            intent = f"{topic.strip()} {goal.strip()}"
            if intent not in intents:
                intents.append(intent)

        # Filter out empty intents and normalize
        return [intent for intent in intents if intent.strip()]
