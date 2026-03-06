# Architecture

## Overview

AI Data Analyst follows a **pipeline architecture** where each step is handled by a specialized skill. This design ensures separation of concerns, testability, and easy extensibility.

## Pipeline Flow

```
┌──────────────┐     ┌───────────────┐     ┌───────────────┐     ┌────────────────┐
│   User       │────▶│ SQL Generator │────▶│ SQL Validator  │────▶│ Query Executor │
│   Question   │     │   (LLM)       │     │   (Safety)     │     │   (Database)   │
└──────────────┘     └───────────────┘     └───────────────┘     └────────────────┘
       │                    ▲                                            │
       │              ┌─────┴──────┐                                    ▼
       │              │  Schema    │                          ┌────────────────┐
       │              │  Inspector │                          │ Insight Analyst │
       │              └────────────┘                          │    (LLM)       │
       │                                                      └────────────────┘
       │                                                             │
       ▼                                                             ▼
┌──────────────┐     ┌───────────────┐     ┌───────────────┐  ┌──────────────┐
│   Report     │◀────│     KPI       │     │    Chart       │──│   Final      │
│   Builder    │◀────│   Explainer   │     │  Recommender   │──│   Response   │
└──────────────┘     └───────────────┘     └───────────────┘  └──────────────┘
```

## Layer Breakdown

### 1. API Layer (`app/api/`)
- FastAPI routes for health, schema, and question endpoints
- Dependency injection for the pipeline singleton
- Request validation via Pydantic

### 2. Skills Layer (`app/skills/`)
Each skill is a self-contained class with clear inputs/outputs:

- **SchemaInspector**: Uses SQLAlchemy `inspect()` to read table metadata and generate a text prompt for the LLM
- **SQLGenerator**: Sends schema context + user question to LLM, returns raw SQL
- **SQLValidator**: Multi-layer validation using sqlparse + regex (keyword check, injection detection, table allowlist, CTE awareness)
- **QueryExecutor**: Executes validated SQL via SQLAlchemy `text()`, returns list of dicts
- **InsightAnalyst**: Sends results to LLM for interpretation, with fallback for LLM failures
- **ChartRecommender**: Rule-based chart type selection using keyword heuristics
- **KPIExplainer**: Direct database queries for standard metrics (revenue, AOV, customer counts)
- **ReportBuilder**: Assembles all outputs into an `AnalysisResponse`

### 3. Services Layer (`app/services/`)
- **AnalysisPipeline**: Orchestrates the full skill chain with error handling at each step

### 4. Data Layer (`app/db/`)
- SQLAlchemy 2.0 ORM models
- Connection management with `pool_pre_ping`
- Synthetic data generator with realistic patterns

### 5. LLM Layer (`app/llm/`)
- OpenAI SDK wrapper supporting any compatible API
- JSON parsing with markdown code block extraction

## Design Decisions

1. **Sync over async**: The pipeline is synchronous because LLM calls are the bottleneck and there's no concurrent request benefit within a single analysis
2. **SQLite for tests**: All tests run against SQLite without Docker, making CI fast and simple
3. **Rule-based chart selection**: Avoids an LLM call for visualization decisions; keywords and data structure are sufficient
4. **KPIs from direct queries**: Computed directly from DB rather than derived from LLM output, ensuring accuracy
5. **Schema caching**: Schema context is computed once per pipeline instance since it doesn't change at runtime
