"""Tests for the SQLValidator skill."""

import pytest

from app.skills.sql_validator import SQLValidationError, SQLValidator


@pytest.fixture
def validator():
    return SQLValidator()


class TestSelectQueries:
    def test_simple_select(self, validator):
        sql = "SELECT * FROM customers"
        assert validator.validate(sql) == "SELECT * FROM customers"

    def test_select_with_join(self, validator):
        sql = """
        SELECT c.customer_name, SUM(s.total_amount)
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        GROUP BY c.customer_name
        """
        result = validator.validate(sql)
        assert "SELECT" in result

    def test_select_with_cte(self, validator):
        sql = """
        WITH monthly AS (
            SELECT strftime('%Y-%m', order_date) as month, SUM(total_amount) as revenue
            FROM sales GROUP BY 1
        )
        SELECT * FROM monthly
        """
        result = validator.validate(sql)
        assert "WITH" in result

    def test_select_with_subquery(self, validator):
        sql = """
        SELECT * FROM customers
        WHERE customer_id IN (SELECT DISTINCT customer_id FROM sales)
        """
        result = validator.validate(sql)
        assert "SELECT" in result


class TestForbiddenKeywords:
    def test_drop_table(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("DROP TABLE customers")

    def test_delete(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("DELETE FROM customers WHERE customer_id = 1")

    def test_update(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("UPDATE customers SET is_active = false")

    def test_insert(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("INSERT INTO customers (customer_name) VALUES ('test')")

    def test_alter(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("ALTER TABLE customers ADD COLUMN foo TEXT")

    def test_truncate(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("TRUNCATE TABLE customers")

    def test_grant(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("GRANT ALL ON customers TO public")

    def test_create(self, validator):
        with pytest.raises(SQLValidationError, match="Forbidden keyword"):
            validator.validate("CREATE TABLE hacked (id INT)")


class TestInjectionPatterns:
    def test_sql_comment(self, validator):
        with pytest.raises(SQLValidationError):
            validator.validate("SELECT * FROM customers -- DROP TABLE")

    def test_block_comment(self, validator):
        with pytest.raises(SQLValidationError, match="injection"):
            validator.validate("SELECT * FROM customers /* malicious */")

    def test_multiple_statements(self, validator):
        with pytest.raises(SQLValidationError):
            validator.validate("SELECT 1; DROP TABLE customers")

    def test_sleep_injection(self, validator):
        with pytest.raises(SQLValidationError, match="injection"):
            validator.validate("SELECT pg_sleep(10)")


class TestTableAllowlist:
    def test_unknown_table(self, validator):
        with pytest.raises(SQLValidationError, match="not allowed"):
            validator.validate("SELECT * FROM users")

    def test_system_table(self, validator):
        with pytest.raises(SQLValidationError, match="not allowed"):
            validator.validate("SELECT * FROM pg_catalog")

    def test_allowed_tables(self, validator):
        for table in ("customers", "products", "sales"):
            result = validator.validate(f"SELECT * FROM {table}")
            assert table in result


class TestEdgeCases:
    def test_empty_query(self, validator):
        with pytest.raises(SQLValidationError, match="Empty"):
            validator.validate("")

    def test_whitespace_query(self, validator):
        with pytest.raises(SQLValidationError, match="Empty"):
            validator.validate("   ")

    def test_semicolon_stripped(self, validator):
        result = validator.validate("SELECT * FROM customers;")
        assert not result.endswith(";")
