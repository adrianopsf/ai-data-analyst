"""Tests for the ReportBuilder skill."""

from app.schemas.api import ChartSpec, KPI
from app.skills.report_builder import ReportBuilder


def test_build_success():
    builder = ReportBuilder()
    result = builder.build(
        question="What is the total revenue?",
        sql_query="SELECT SUM(total_amount) FROM sales",
        data=[{"total": 50000}],
        insights={"summary": "Total revenue is $50,000", "insights": ["Strong growth"], "possible_causes": []},
        kpis=[KPI(name="Revenue", value="$50,000")],
        chart=None,
    )
    assert result.question == "What is the total revenue?"
    assert result.summary == "Total revenue is $50,000"
    assert result.row_count == 1
    assert result.error is None


def test_build_with_chart():
    builder = ReportBuilder()
    chart = ChartSpec(
        chart_type="bar", title="Revenue by Region",
        x_column="region", y_column="revenue",
    )
    result = builder.build(
        question="Revenue by region",
        sql_query="SELECT ...",
        data=[{"region": "A", "revenue": 1000}],
        insights={"summary": "Test", "insights": [], "possible_causes": []},
        kpis=[],
        chart=chart,
    )
    assert result.chart is not None
    assert result.chart.chart_type == "bar"


def test_build_error():
    builder = ReportBuilder()
    result = builder.build_error("Bad question", "SQL validation failed")
    assert result.error == "SQL validation failed"
    assert result.data == []
    assert result.sql_query == ""


def test_data_capped_at_100():
    builder = ReportBuilder()
    big_data = [{"x": i} for i in range(500)]
    result = builder.build(
        question="test", sql_query="SELECT 1", data=big_data,
        insights={"summary": "test", "insights": [], "possible_causes": []},
        kpis=[], chart=None,
    )
    assert len(result.data) == 100
    assert result.row_count == 500
