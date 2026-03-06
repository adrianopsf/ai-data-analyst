"""SQL Generator — converts natural language questions to SQL using an LLM."""

import logging

from app.llm.client import LLMClient

logger = logging.getLogger("ai_data_analyst")

SYSTEM_PROMPT = """You are a SQL expert. Generate a single PostgreSQL-compatible SELECT query to answer the user's question.

RULES:
1. ONLY generate SELECT statements. Never use INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE, GRANT, or any DDL/DML.
2. Use ONLY the tables and columns from the provided schema.
3. Use standard SQL functions compatible with both PostgreSQL and SQLite.
4. For date filtering, use standard comparison operators on the order_date column (DATE type, format YYYY-MM-DD).
5. When the question mentions "this month" or "current month", use the year 2024 and the most recent month in the data.
6. Use meaningful column aliases with AS.
7. Add ORDER BY when results benefit from sorting.
8. Use LIMIT when returning top/bottom N results.
9. For percentage calculations, multiply by 100.0 and round to 2 decimal places.
10. When computing revenue, use the total_amount column from the sales table (already computed).
11. When the user asks about "receita" or "revenue", they mean SUM(total_amount).
12. When the user asks about "ticket médio" or "average ticket", they mean AVG(total_amount).
13. For period comparisons, use subqueries or CTEs.
14. When asked about inactive customers, check the is_active column or look at recency of orders.

Respond with ONLY the SQL query, nothing else. No markdown, no explanation, just the raw SQL."""


class SQLGenerator:
    """Generates SQL queries from natural language questions using LLM."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def generate(self, question: str, schema_context: str) -> str:
        """Convert a natural language question to a SQL query."""
        user_message = f"""Schema:
{schema_context}

Question: {question}

Generate the SQL query:"""

        logger.info("Generating SQL for: %s", question[:100])
        sql = self.llm.chat(SYSTEM_PROMPT, user_message, temperature=0.0)

        # Clean up the response
        sql = sql.strip()
        if sql.startswith("```"):
            lines = sql.split("\n")
            lines = [l for l in lines[1:] if not l.strip().startswith("```")]
            sql = "\n".join(lines).strip()

        logger.info("Generated SQL: %s", sql[:200])
        return sql
