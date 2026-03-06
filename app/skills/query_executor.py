"""Query Executor — safely executes validated SQL and returns structured results."""

import logging

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.core.config import settings

logger = logging.getLogger("ai_data_analyst")


class QueryExecutionError(Exception):
    """Raised when query execution fails."""

    pass


class QueryExecutor:
    """Executes validated SQL queries against the database."""

    def __init__(self, engine: Engine):
        self.engine = engine
        self.max_rows = settings.sql_max_rows

    def execute(self, sql: str) -> list[dict]:
        """Execute a SQL query and return results as list of dicts."""
        logger.info("Executing query: %s", sql[:200])

        try:
            with self.engine.connect() as conn:
                result = conn.execute(text(sql))
                columns = list(result.keys())
                rows = result.fetchmany(self.max_rows)

                data = [dict(zip(columns, row)) for row in rows]

                logger.info("Query returned %d rows, %d columns", len(data), len(columns))
                return data

        except Exception as e:
            logger.error("Query execution failed: %s", str(e))
            raise QueryExecutionError(f"Failed to execute query: {str(e)}") from e

    def execute_with_metadata(self, sql: str) -> dict:
        """Execute query and return results with metadata."""
        data = self.execute(sql)
        columns = list(data[0].keys()) if data else []

        return {
            "data": data,
            "columns": columns,
            "row_count": len(data),
            "truncated": len(data) >= self.max_rows,
        }
