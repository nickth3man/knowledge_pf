"""Content client interface and base implementations."""

from abc import ABC, abstractmethod
from typing import Protocol, Union

from ...domain import DocumentPayload, SourceDescriptor


class ContentClient(Protocol):
    """Protocol for content fetching clients."""

    def fetch(self, source: Union[SourceDescriptor, str]) -> DocumentPayload:
        """Fetch content from a source.

        Args:
            source: Source descriptor or URL string

        Returns:
            Normalized document payload
        """
        ...


class BaseContentClient(ABC):
    """Base class for content clients with common functionality."""

    @abstractmethod
    def fetch(self, source: Union[SourceDescriptor, str]) -> DocumentPayload:
        """Fetch content from a source."""
        pass
