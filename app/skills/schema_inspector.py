"""Schema Inspector — reads database schema and generates context for the LLM."""

import logging

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

logger = logging.getLogger("ai_data_analyst")

ALLOWED_TABLES = {"customers", "products", "sales"}


class SchemaInspector:
    """Inspects the database schema and produces a structured description for LLM prompts."""

    def __init__(self, engine: Engine):
        self.engine = engine

    def get_tables(self) -> list[str]:
        """Return list of allowed table names present in the database."""
        inspector = inspect(self.engine)
        all_tables = set(inspector.get_table_names())
        return sorted(all_tables & ALLOWED_TABLES)

    def get_table_info(self, table_name: str) -> dict:
        """Return columns, types, primary keys, and foreign keys for a table."""
        if table_name not in ALLOWED_TABLES:
            raise ValueError(f"Table '{table_name}' is not in the allowed set.")

        inspector = inspect(self.engine)
        columns = []
        for col in inspector.get_columns(table_name):
            columns.append(
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col.get("nullable", True),
                }
            )

        pk = inspector.get_pk_constraint(table_name)
        fks = inspector.get_foreign_keys(table_name)

        return {
            "table": table_name,
            "columns": columns,
            "primary_key": pk.get("constrained_columns", []),
            "foreign_keys": [
                {
                    "columns": fk["constrained_columns"],
                    "referred_table": fk["referred_table"],
                    "referred_columns": fk["referred_columns"],
                }
                for fk in fks
            ],
        }

    def get_full_schema(self) -> list[dict]:
        """Return schema info for all allowed tables."""
        return [self.get_table_info(t) for t in self.get_tables()]

    def get_sample_values(self, table_name: str, column: str, limit: int = 10) -> list:
        """Return sample distinct values for a column (useful for enum-like fields)."""
        if table_name not in ALLOWED_TABLES:
            return []
        with self.engine.connect() as conn:
            result = conn.execute(
                text(f"SELECT DISTINCT {column} FROM {table_name} LIMIT :limit"),  # noqa: S608
                {"limit": limit},
            )
            return [row[0] for row in result]

    def get_schema_prompt(self) -> str:
        """Generate a text description of the schema for LLM context."""
        tables = self.get_full_schema()
        lines = ["DATABASE SCHEMA:", ""]

        for t in tables:
            lines.append(f"Table: {t['table']}")
            lines.append(f"  Primary Key: {', '.join(t['primary_key'])}")

            for col in t["columns"]:
                nullable = "NULL" if col["nullable"] else "NOT NULL"
                lines.append(f"  - {col['name']} ({col['type']}) {nullable}")

            if t["foreign_keys"]:
                for fk in t["foreign_keys"]:
                    lines.append(
                        f"  FK: {', '.join(fk['columns'])} -> "
                        f"{fk['referred_table']}({', '.join(fk['referred_columns'])})"
                    )
            lines.append("")

        # Add useful context about column values
        enum_columns = {
            "customers": ["region", "segment", "gender"],
            "products": ["category", "subcategory"],
            "sales": ["sales_channel", "payment_method", "order_status"],
        }

        lines.append("KNOWN COLUMN VALUES:")
        for table_name in self.get_tables():
            for col in enum_columns.get(table_name, []):
                try:
                    values = self.get_sample_values(table_name, col, limit=20)
                    if values:
                        lines.append(f"  {table_name}.{col}: {values}")
                except Exception:
                    pass

        lines.append("")
        lines.append("RELATIONSHIPS:")
        lines.append("  sales.customer_id -> customers.customer_id")
        lines.append("  sales.product_id -> products.product_id")

        return "\n".join(lines)
