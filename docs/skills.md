# Skills Reference

## 1. Schema Inspector (`app/skills/schema_inspector.py`)

Reads database metadata and generates context for LLM prompts.

**Methods:**
- `get_tables()` — Returns list of allowed table names
- `get_table_info(table)` — Returns columns, types, PKs, FKs for a table
- `get_full_schema()` — Returns schema info for all tables
- `get_sample_values(table, column)` — Returns distinct values for enum-like columns
- `get_schema_prompt()` — Generates a full text description for LLM context

**Safety:** Only exposes tables in the `ALLOWED_TABLES` set.

---

## 2. SQL Generator (`app/skills/sql_generator.py`)

Converts natural language questions to SQL using LLM.

**Methods:**
- `generate(question, schema_context)` — Returns a SQL query string

**Prompt engineering:**
- Forces SELECT-only output
- Includes schema context and column value examples
- Handles date filtering, aggregations, comparisons
- Temperature set to 0.0 for deterministic output

---

## 3. SQL Validator (`app/skills/sql_validator.py`)

Multi-layer SQL validation before execution.

**Methods:**
- `validate(sql)` — Returns cleaned SQL or raises `SQLValidationError`

**Validation layers:**
1. Forbidden keyword check (DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE, CREATE, GRANT, etc.)
2. Injection pattern detection (comments, sleep, piggyback, file operations)
3. Statement type check (must start with SELECT or WITH)
4. Table allowlist check (with CTE alias support)
5. Multi-statement rejection

---

## 4. Query Executor (`app/skills/query_executor.py`)

Executes validated SQL and returns structured results.

**Methods:**
- `execute(sql)` — Returns `list[dict]`
- `execute_with_metadata(sql)` — Returns data + column names + row count + truncation flag

**Safety:** Respects `SQL_MAX_ROWS` limit, uses parameterized execution via SQLAlchemy `text()`.

---

## 5. Insight Analyst (`app/skills/insight_analyst.py`)

Interprets query results using LLM.

**Methods:**
- `analyze(question, sql, data)` — Returns `{summary, insights, possible_causes}`

**Features:**
- Sends limited data sample to LLM (max 50 rows)
- JSON output parsing with fallback
- Provides summary, insights list, and possible cause hypotheses

---

## 6. Chart Recommender (`app/skills/chart_recommender.py`)

Rule-based chart type recommendation.

**Methods:**
- `recommend(question, columns, data)` — Returns `ChartSpec` or `None`

**Chart types:**
- `line` — temporal data with trends
- `bar` — categorical comparisons
- `hbar` — rankings
- `pie` — distributions (small datasets)
- `scatter` — correlations

**Decision logic:** Uses keyword matching + data structure analysis. No LLM call needed.

---

## 7. KPI Explainer (`app/skills/kpi_explainer.py`)

Computes standard KPIs directly from the database.

**Methods:**
- `compute_kpis(question, data)` — Returns `list[KPI]`

**KPIs computed:**
- Total Revenue, Total Orders, Average Order Value
- Average/Min/Max Ticket
- Total Customers, Active Customers, Recent Buyers (90d)

**Context-aware:** Only computes KPIs relevant to the question keywords.

---

## 8. Report Builder (`app/skills/report_builder.py`)

Assembles the final response from all skill outputs.

**Methods:**
- `build(question, sql_query, data, insights, kpis, chart)` — Returns `AnalysisResponse`
- `build_error(question, error)` — Returns error response

**Output includes:** summary, insights + possible causes, KPIs, chart spec, data (capped at 100 rows), row count.
