"""Load plain-text nutrition knowledge files."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class LoadedNutritionDocument:
    """One source file after reading from disk."""

    source_file: str
    text: str


def load_nutrition_txts(docs_dir: Path) -> list[LoadedNutritionDocument]:
    """Read every `*.txt` in ``docs_dir``, sorted by filename."""
    if not docs_dir.is_dir():
        msg = f"Nutrition docs directory does not exist: {docs_dir}"
        raise FileNotFoundError(msg)

    documents: list[LoadedNutritionDocument] = []
    for path in sorted(docs_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            continue
        documents.append(LoadedNutritionDocument(source_file=path.name, text=text))
    return documents
