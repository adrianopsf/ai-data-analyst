"""FastAPI dependency injection."""

from functools import lru_cache

from app.db.connection import engine
from app.llm.client import LLMClient, get_llm_client
from app.services.pipeline import AnalysisPipeline


@lru_cache
def get_pipeline() -> AnalysisPipeline:
    """Get or create the analysis pipeline singleton."""
    llm = get_llm_client()
    return AnalysisPipeline(engine=engine, llm=llm)
