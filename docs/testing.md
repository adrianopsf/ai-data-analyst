# Testing Guide

## Overview

The test suite uses **pytest** with **SQLite** as the test database — no Docker or PostgreSQL needed.

## Running Tests

```bash
# All tests
uv run pytest -v

# Specific test file
uv run pytest tests/test_db.py -v

# Specific test class
uv run pytest tests/test_skills/test_sql_validator.py::TestForbiddenKeywords -v

# With coverage
uv run pytest --cov=app --cov-report=html
```

## Test Structure

```
tests/
├── conftest.py                          # Fixtures: engine, seeded DB, sessions
├── test_db.py                           # Database creation and seeding (10 tests)
├── test_api.py                          # FastAPI endpoint tests (5 tests)
└── test_skills/
    ├── test_schema_inspector.py         # Schema reading (5 tests)
    ├── test_sql_validator.py            # SQL safety validation (22 tests)
    ├── test_query_executor.py           # Query execution (6 tests)
    ├── test_chart_recommender.py        # Chart recommendations (6 tests)
    ├── test_kpi_explainer.py            # KPI computation (5 tests)
    └── test_report_builder.py           # Report assembly (4 tests)
```

**Total: 63 tests**

## Test Categories

### Database Tests (`test_db.py`)
- Table existence verification
- Data population checks (customers, products, sales)
- Field validation (required fields present, correct types)
- Foreign key integrity
- Data quality (realistic values, multiple months, multiple regions)

### SQL Validator Tests (`test_sql_validator.py`)
- Valid SELECT queries (simple, JOIN, CTE, subquery)
- Forbidden keywords (DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE, GRANT, CREATE)
- Injection patterns (comments, multi-statements, sleep, piggyback)
- Table allowlist enforcement
- Edge cases (empty, whitespace, semicolons)

### Query Executor Tests (`test_query_executor.py`)
- Simple and aggregate queries
- JOIN queries
- Result format (list of dicts)
- Error handling for invalid SQL
- Metadata (columns, row count)

### Chart Recommender Tests (`test_chart_recommender.py`)
- Temporal → line chart
- Ranking → horizontal bar
- Distribution → pie chart
- Edge cases (single row, empty data)
- Spec completeness

### KPI Explainer Tests (`test_kpi_explainer.py`)
- Revenue KPIs (total, orders, AOV)
- Customer KPIs (total, active, recent)
- Ticket KPIs (average, min, max)
- Output format (string values)
- KPI count limit

### API Tests (`test_api.py`)
- Root endpoint
- Health check with DB status
- Schema endpoint
- Request validation (empty/missing body)

## Fixtures

| Fixture | Scope | Description |
|---------|-------|-------------|
| `engine` | session | SQLite engine, creates/drops tables |
| `seeded_engine` | session | Engine with 100 customers, ~3000 sales |
| `session` | function | Fresh SQLAlchemy session per test |

## Notes

- Tests run against SQLite, not PostgreSQL
- No LLM calls in tests (skills that use LLM are tested via integration when API key is available)
- Seed data uses smaller counts (100 customers, 3000 sales) for speed
