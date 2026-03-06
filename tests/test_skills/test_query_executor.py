"""Tests for the QueryExecutor skill."""

import pytest

from app.skills.query_executor import QueryExecutionError, QueryExecutor


def test_simple_query(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    results = executor.execute("SELECT COUNT(*) as total FROM customers")
    assert len(results) == 1
    assert results[0]["total"] > 0


def test_query_returns_dicts(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    results = executor.execute("SELECT customer_id, customer_name FROM customers LIMIT 5")
    assert len(results) == 5
    assert "customer_id" in results[0]
    assert "customer_name" in results[0]


def test_aggregation_query(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    results = executor.execute("""
        SELECT region, COUNT(*) as count
        FROM customers
        GROUP BY region
    """)
    assert len(results) > 0
    assert "region" in results[0]
    assert "count" in results[0]


def test_join_query(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    results = executor.execute("""
        SELECT c.customer_name, s.total_amount
        FROM sales s
        JOIN customers c ON s.customer_id = c.customer_id
        LIMIT 10
    """)
    assert len(results) == 10
    assert "customer_name" in results[0]
    assert "total_amount" in results[0]


def test_invalid_sql_raises(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    with pytest.raises(QueryExecutionError):
        executor.execute("SELECT * FROM nonexistent_table")


def test_execute_with_metadata(seeded_engine):
    executor = QueryExecutor(seeded_engine)
    result = executor.execute_with_metadata("SELECT * FROM products LIMIT 3")
    assert result["row_count"] == 3
    assert "data" in result
    assert "columns" in result
    assert len(result["columns"]) > 0
