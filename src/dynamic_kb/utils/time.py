"""Time helpers shared across utilities and nodes."""
from __future__ import annotations

from datetime import datetime, timezone


def utc_now() -> str:
    """Return the current UTC timestamp in ISO8601 format with a trailing Z."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


__all__ = ["utc_now"]
