"""Filesystem anchors for data and vector stores (no I/O here)."""

from pathlib import Path


def project_root() -> Path:
    """Return the repository root directory (parent of the `nutrios` package)."""
    return Path(__file__).resolve().parents[2]
