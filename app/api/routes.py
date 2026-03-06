"""FastAPI route definitions."""

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import get_pipeline
from app.db.connection import check_connection, engine
from app.schemas.api import AnalysisResponse, HealthResponse, QuestionRequest, SchemaResponse
from app.services.pipeline import AnalysisPipeline
from app.skills.schema_inspector import SchemaInspector

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    """Check API and database health."""
    db_ok = check_connection()
    tables = []
    if db_ok:
        inspector = SchemaInspector(engine)
        tables = inspector.get_tables()

    return HealthResponse(
        status="healthy" if db_ok else "degraded",
        database=db_ok,
        tables=tables,
    )


@router.get("/schema", response_model=SchemaResponse)
def get_schema():
    """Return database schema information."""
    inspector = SchemaInspector(engine)
    return SchemaResponse(tables=inspector.get_full_schema())


@router.post("/ask", response_model=AnalysisResponse)
def ask_question(
    request: QuestionRequest,
    pipeline: AnalysisPipeline = Depends(get_pipeline),
):
    """Ask a natural language question about the CRM data."""
    try:
        return pipeline.run(request.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
