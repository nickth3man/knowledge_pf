"""Unified content service protocol consolidating infrastructure and services layers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, Union, runtime_checkable

from ...domain import DocumentPayload, SourceDescriptor


@runtime_checkable
class ContentService(Protocol):
    """Unified content service protocol."""

    def fetch_content(
        self,
        source: Union[SourceDescriptor, str]
    ) -> DocumentPayload:
        """Fetch content from a source.

        Args:
            source: Source descriptor or URL string

        Returns:
            Document payload with content and metadata
        """
        ...


class BaseContentService(ABC):
    """Base implementation with common content functionality."""

    @abstractmethod
    def fetch_content(
        self,
        source: Union[SourceDescriptor, str]
    ) -> DocumentPayload:
        """Abstract method for content fetching."""
        ...


# Backward compatibility aliases
ContentClient = ContentService
BaseContentClient = BaseContentService

__all__ = ["ContentService", "BaseContentService", "ContentClient", "BaseContentClient"]
