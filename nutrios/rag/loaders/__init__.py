"""Document loaders for RAG ingestion."""

from nutrios.rag.loaders.nutrition_txt import LoadedNutritionDocument, load_nutrition_txts

__all__ = ["LoadedNutritionDocument", "load_nutrition_txts"]
