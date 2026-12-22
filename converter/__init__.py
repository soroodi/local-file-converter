"""Local file converter — conversion engine package."""

from __future__ import annotations

__version__ = "1.0.0"

from . import formats  # noqa: F401
from .registry import Registry  # noqa: F401

__all__ = ["formats", "Registry"]
