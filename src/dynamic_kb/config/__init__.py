"""Configuration management for the Dynamic Knowledge Base system."""
from .settings import Settings
from .research import ResearchConfig
from .validation import validate_config

__all__ = ["Settings", "ResearchConfig", "validate_config"]

