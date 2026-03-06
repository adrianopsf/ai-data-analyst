"""Pydantic schemas for API request/response models."""

from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    """User question input."""

    question: str = Field(..., min_length=3, max_length=1000, description="Natural language question")


class ChartSpec(BaseModel):
    """Chart recommendation."""

    chart_type: str = Field(description="Type of chart: bar, line, pie, scatter, hbar")
    title: str = Field(description="Chart title")
    x_column: str = Field(description="Column for x-axis")
    y_column: str = Field(description="Column for y-axis")
    x_label: str = Field(default="", description="X-axis label")
    y_label: str = Field(default="", description="Y-axis label")


class KPI(BaseModel):
    """A single KPI metric."""

    name: str
    value: str
    change: str = Field(default="", description="Change vs previous period")
    interpretation: str = Field(default="")


class AnalysisResponse(BaseModel):
    """Full response to a user question."""

    question: str
    sql_query: str
    data: list[dict]
    summary: str
    insights: list[str] = Field(default_factory=list)
    kpis: list[KPI] = Field(default_factory=list)
    chart: ChartSpec | None = None
    row_count: int = 0
    error: str | None = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    database: bool
    tables: list[str]


class SchemaResponse(BaseModel):
    """Database schema info."""

    tables: list[dict]
