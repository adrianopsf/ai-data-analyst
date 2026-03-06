"""Tests for the SchemaInspector skill."""

import pytest

from app.skills.schema_inspector import SchemaInspector


def test_get_tables(seeded_engine):
    inspector = SchemaInspector(seeded_engine)
    tables = inspector.get_tables()
    assert "customers" in tables
    assert "products" in tables
    assert "sales" in tables


def test_get_table_info(seeded_engine):
    inspector = SchemaInspector(seeded_engine)
    info = inspector.get_table_info("customers")
    assert info["table"] == "customers"
    col_names = [c["name"] for c in info["columns"]]
    assert "customer_id" in col_names
    assert "customer_name" in col_names
    assert "region" in col_names


def test_disallowed_table(seeded_engine):
    inspector = SchemaInspector(seeded_engine)
    with pytest.raises(ValueError, match="not in the allowed set"):
        inspector.get_table_info("users")


def test_schema_prompt(seeded_engine):
    inspector = SchemaInspector(seeded_engine)
    prompt = inspector.get_schema_prompt()
    assert "Table: customers" in prompt
    assert "Table: products" in prompt
    assert "Table: sales" in prompt
    assert "customer_id" in prompt


def test_sample_values(seeded_engine):
    inspector = SchemaInspector(seeded_engine)
    regions = inspector.get_sample_values("customers", "region")
    assert len(regions) > 0
    assert all(isinstance(r, str) for r in regions)
