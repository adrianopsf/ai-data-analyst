# AI Data Analyst

An AI-powered data analyst that answers natural language questions about CRM sales data. It generates SQL automatically, executes queries safely, and provides insights with visualizations.

## Architecture

```
User Question → SQL Generator → SQL Validator → Query Executor → Insight Analyst → Report Builder
                     ↑                                                ↓
              Schema Inspector                              Chart Recommender + KPI Explainer
```

The system follows an 8-skill pipeline architecture:

| Skill | Responsibility |
|-------|---------------|
| **Schema Inspector** | Reads DB schema, generates LLM context |
| **SQL Generator** | Converts natural language → SQL via LLM |
| **SQL Validator** | Validates SQL safety (SELECT-only, injection prevention) |
| **Query Executor** | Executes validated queries, returns structured results |
| **Insight Analyst** | Interprets results, generates explanations via LLM |
| **Chart Recommender** | Recommends visualization type based on data |
| **KPI Explainer** | Computes revenue, ticket, customer KPIs |
| **Report Builder** | Assembles final structured response |

## Stack

- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.0
- **Database**: PostgreSQL (Docker) / SQLite (testing)
- **LLM**: OpenAI-compatible API (configurable)
- **Frontend**: Streamlit
- **Validation**: sqlparse, regex-based injection detection
- **Visualization**: Plotly
- **Package Manager**: uv

## Quick Start

### Prerequisites
- Python 3.11+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker & Docker Compose *(optional — only needed for PostgreSQL)*

### 1. Clone and Install

```bash
git clone https://github.com/YOUR_USERNAME/ai-data-analyst.git
cd ai-data-analyst
uv sync --all-groups
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your LLM API key:

```env
LLM_API_KEY=sk-your-openai-key-here
```

> **Note:** The LLM key is required for SQL generation and insight analysis.
> Without it, the `/ask` endpoint will return an error at the SQL generation step.
> All other endpoints (`/health`, `/schema`) and all tests work without a key.

### 3. Choose Your Database

**Option A — SQLite (simplest, no Docker needed):**

```bash
# Set in .env:
DATABASE_URL=sqlite:///crm_analytics.db
```

**Option B — PostgreSQL (production-like):**

```bash
# Set in .env:
DATABASE_URL=postgresql://analyst:analyst@localhost:5432/crm_analytics

# Start PostgreSQL:
docker compose up db -d
```

### 4. Create Tables and Seed Data

```bash
uv run python -m scripts.seed_db
```

This creates the schema and populates ~300 customers, ~53 products, and ~12,800 sales records.

### 5. Run the API

```bash
uv run uvicorn app.main:app --reload --port 8000
```

- API root: http://localhost:8000
- Swagger docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

### 6. Run the Frontend (optional)

```bash
uv run streamlit run frontend/streamlit_app.py
```

Frontend at http://localhost:8501

### 7. Run Tests

```bash
uv run pytest -v
```

Tests use SQLite automatically — no Docker or API key needed. All 63 tests should pass.

### Using Makefile

```bash
make dev          # Install all dependencies
make db-up        # Start PostgreSQL (Docker)
make seed         # Populate database
make api          # Start API server
make frontend     # Start Streamlit
make test         # Run tests
make reset        # Drop + recreate + reseed database
```

## Docker Compose (Full Stack)

```bash
cp .env.example .env
# Edit .env with your LLM_API_KEY
docker compose up
```

- API: http://localhost:8000
- Frontend: http://localhost:8501
- PostgreSQL: localhost:5432

## Running Tests

```bash
uv run pytest -v
```

Tests use SQLite in-memory — no external database needed.

## Example Questions

- What was the total revenue in 2024?
- Which are the top 5 products by revenue?
- Compare sales in January vs February
- Which customers are inactive for over 90 days?
- What is the revenue breakdown by region?
- Which category had the highest growth?
- What is the average ticket by sales channel?
- Which products have high volume but low revenue?
- Who are the top 10 customers by total spend?
- What is the monthly revenue trend?

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Health check with DB status |
| GET | `/api/v1/schema` | Database schema info |
| POST | `/api/v1/ask` | Ask a natural language question |

### POST /api/v1/ask

```json
{
  "question": "What was the total revenue in January?"
}
```

Response includes: `summary`, `sql_query`, `data`, `insights`, `kpis`, `chart` spec, `row_count`.

## SQL Safety

- Only SELECT statements allowed
- Forbidden keywords: INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT, etc.
- SQL injection pattern detection (comments, sleep, piggyback)
- Table allowlist enforcement (only customers, products, sales)
- CTE alias support
- Single-statement enforcement

## Project Structure

```
ai-data-analyst/
├── app/
│   ├── api/            # FastAPI routes and dependencies
│   ├── core/           # Config and logging
│   ├── db/             # Models, connection, seed data
│   ├── llm/            # LLM client abstraction
│   ├── schemas/        # Pydantic request/response models
│   ├── services/       # Pipeline orchestration
│   ├── skills/         # 8 modular analysis skills
│   └── main.py         # FastAPI app entrypoint
├── frontend/           # Streamlit UI
├── scripts/            # DB management scripts
├── tests/              # pytest test suite (63 tests)
├── docs/               # Architecture and design docs
├── docker-compose.yml
├── Makefile
└── pyproject.toml
```

## Roadmap

- [ ] Streaming responses for long analyses
- [ ] Conversation memory (multi-turn questions)
- [ ] Export reports as PDF
- [ ] More chart types (heatmap, funnel)
- [ ] Caching layer for repeated queries
- [ ] Role-based access control
- [ ] Support for additional database backends
- [ ] Automated anomaly detection
