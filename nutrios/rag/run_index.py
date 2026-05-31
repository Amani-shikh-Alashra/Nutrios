"""CLI entry: index starter nutrition .txt files into ChromaDB."""

from __future__ import annotations

import sys

from nutrios.core.config import get_settings
from nutrios.rag.errors import RagIngestionError
from nutrios.rag.ingestion import ingest_nutrition_txt_files


def main() -> int:
    try:
        count = ingest_nutrition_txt_files(get_settings())
    except RagIngestionError as exc:
        print(f"Ingestion failed: {exc}", file=sys.stderr)
        return 1
    print(f"Indexed {count} chunks into ChromaDB.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
