"""Tests for the KPIExplainer skill."""

from app.skills.kpi_explainer import KPIExplainer


def test_revenue_kpis(seeded_engine):
    explainer = KPIExplainer(seeded_engine)
    kpis = explainer.compute_kpis("What is the total revenue?", [])
    names = [k.name for k in kpis]
    assert "Total Revenue" in names
    assert "Total Orders" in names


def test_customer_kpis(seeded_engine):
    explainer = KPIExplainer(seeded_engine)
    kpis = explainer.compute_kpis("How many customers are active?", [])
    names = [k.name for k in kpis]
    assert "Total Customers" in names
    assert "Active Customers" in names


def test_ticket_kpis(seeded_engine):
    explainer = KPIExplainer(seeded_engine)
    kpis = explainer.compute_kpis("What is the average ticket?", [])
    names = [k.name for k in kpis]
    assert "Average Ticket" in names


def test_kpi_values_are_strings(seeded_engine):
    explainer = KPIExplainer(seeded_engine)
    kpis = explainer.compute_kpis("Total revenue", [])
    for kpi in kpis:
        assert isinstance(kpi.value, str)
        assert isinstance(kpi.name, str)


def test_kpi_limit(seeded_engine):
    explainer = KPIExplainer(seeded_engine)
    kpis = explainer.compute_kpis("revenue ticket customer churn active", [])
    assert len(kpis) <= 8
