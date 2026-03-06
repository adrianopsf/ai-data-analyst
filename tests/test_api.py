"""Tests for the FastAPI endpoints."""

import os

os.environ["DATABASE_URL"] = "sqlite:///test_crm.db"
os.environ["LLM_API_KEY"] = "test-key"

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "AI Data Analyst" in resp.json()["message"]


def test_health(seeded_engine):
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] in ("healthy", "degraded")
    assert "database" in data


def test_schema(seeded_engine):
    resp = client.get("/api/v1/schema")
    assert resp.status_code == 200
    data = resp.json()
    assert "tables" in data
    table_names = [t["table"] for t in data["tables"]]
    assert "customers" in table_names
    assert "products" in table_names
    assert "sales" in table_names


def test_ask_requires_body():
    resp = client.post("/api/v1/ask")
    assert resp.status_code == 422


def test_ask_empty_question():
    resp = client.post("/api/v1/ask", json={"question": ""})
    assert resp.status_code == 422
