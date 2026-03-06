"""SQL Validator — ensures generated SQL is safe before execution."""

import logging
import re

import sqlparse

logger = logging.getLogger("ai_data_analyst")

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "GRANT",
    "REVOKE",
    "EXEC",
    "EXECUTE",
    "MERGE",
    "UPSERT",
    "REPLACE",
    "CALL",
    "INTO",  # prevents SELECT INTO / INSERT INTO
}

ALLOWED_TABLES = {"customers", "products", "sales"}

# Patterns that indicate prompt injection attempts
INJECTION_PATTERNS = [
    r";\s*(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE)",
    r"--",  # SQL comments (could hide injections)
    r"/\*",  # Block comments
    r"xp_",  # SQL Server extended procedures
    r"sp_",  # SQL Server stored procedures
    r"SLEEP\s*\(",  # Time-based injection
    r"BENCHMARK\s*\(",
    r"WAITFOR\s+DELAY",
    r"pg_sleep",
    r"LOAD_FILE",
    r"INTO\s+OUTFILE",
    r"INTO\s+DUMPFILE",
]


class SQLValidationError(Exception):
    """Raised when SQL validation fails."""

    pass


class SQLValidator:
    """Validates SQL queries for safety and correctness."""

    def __init__(self, allowed_tables: set[str] | None = None):
        self.allowed_tables = allowed_tables or ALLOWED_TABLES

    def validate(self, sql: str) -> str:
        """Validate and return the cleaned SQL. Raises SQLValidationError on issues."""
        if not sql or not sql.strip():
            raise SQLValidationError("Empty SQL query.")

        sql = sql.strip().rstrip(";")

        self._check_forbidden_keywords(sql)
        self._check_injection_patterns(sql)
        self._check_is_select(sql)
        self._check_tables(sql)
        self._check_multiple_statements(sql)

        logger.info("SQL validation passed: %s", sql[:100])
        return sql

    def _check_forbidden_keywords(self, sql: str) -> None:
        """Check for forbidden SQL keywords."""
        # Tokenize to handle keywords properly
        upper_sql = sql.upper()
        for keyword in FORBIDDEN_KEYWORDS:
            # Match as whole word (not part of column name)
            pattern = rf"\b{keyword}\b"
            if re.search(pattern, upper_sql):
                raise SQLValidationError(
                    f"Forbidden keyword '{keyword}' detected. Only SELECT queries are allowed."
                )

    def _check_injection_patterns(self, sql: str) -> None:
        """Check for SQL injection patterns."""
        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, sql, re.IGNORECASE):
                raise SQLValidationError(
                    f"Potential SQL injection pattern detected: {pattern}"
                )

    def _check_is_select(self, sql: str) -> None:
        """Ensure the query starts with SELECT or WITH (CTE)."""
        parsed = sqlparse.parse(sql)
        if not parsed:
            raise SQLValidationError("Could not parse SQL query.")

        stmt = parsed[0]
        first_token = stmt.token_first(skip_ws=True, skip_cm=True)

        if first_token is None:
            raise SQLValidationError("Empty SQL statement.")

        keyword = first_token.ttype
        value = first_token.value.upper()

        if value not in ("SELECT", "WITH"):
            raise SQLValidationError(
                f"Query must start with SELECT or WITH, got '{value}'."
            )

    def _extract_cte_names(self, sql: str) -> set[str]:
        """Extract CTE (WITH ... AS) alias names so they are not rejected as unknown tables."""
        pattern = r"\bWITH\s+(\w+)\s+AS\s*\("
        ctes = set(re.findall(pattern, sql, re.IGNORECASE))
        # Also handle multiple CTEs: WITH a AS (...), b AS (...)
        multi_pattern = r",\s*(\w+)\s+AS\s*\("
        ctes |= set(re.findall(multi_pattern, sql, re.IGNORECASE))
        return ctes

    def _check_tables(self, sql: str) -> None:
        """Verify that only allowed tables are referenced."""
        # Extract potential table references using simple regex
        table_pattern = r"(?:FROM|JOIN)\s+(\w+)"
        found_tables = set(re.findall(table_pattern, sql, re.IGNORECASE))

        # Filter out SQL keywords that might be matched
        sql_keywords = {"SELECT", "WHERE", "AND", "OR", "ON", "AS", "IN", "NOT", "NULL", "CASE"}
        found_tables -= sql_keywords

        # CTE aliases are valid table references within the query
        cte_names = self._extract_cte_names(sql)

        allowed_lower = {t.lower() for t in self.allowed_tables} | {c.lower() for c in cte_names}
        for table in found_tables:
            if table.lower() not in allowed_lower:
                raise SQLValidationError(
                    f"Table '{table}' is not allowed. Allowed tables: {self.allowed_tables}"
                )

    def _check_multiple_statements(self, sql: str) -> None:
        """Reject queries with multiple statements (piggyback attacks)."""
        parsed = sqlparse.parse(sql)
        # Filter out empty statements
        statements = [s for s in parsed if s.tokens and str(s).strip()]
        if len(statements) > 1:
            raise SQLValidationError(
                "Multiple SQL statements detected. Only single queries are allowed."
            )
