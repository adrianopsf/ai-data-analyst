"""Tests for the ChartRecommender skill."""

from app.skills.chart_recommender import ChartRecommender


def test_temporal_data_gets_line_chart():
    recommender = ChartRecommender()
    data = [
        {"month": "2024-01", "revenue": 10000},
        {"month": "2024-02", "revenue": 12000},
        {"month": "2024-03", "revenue": 11000},
    ]
    result = recommender.recommend("What is the monthly revenue trend?", ["month", "revenue"], data)
    assert result is not None
    assert result.chart_type == "line"


def test_ranking_data_gets_hbar():
    recommender = ChartRecommender()
    data = [
        {"product": "A", "revenue": 5000},
        {"product": "B", "revenue": 4000},
        {"product": "C", "revenue": 3000},
    ]
    result = recommender.recommend("Top 5 products by revenue", ["product", "revenue"], data)
    assert result is not None
    assert result.chart_type == "hbar"


def test_distribution_gets_pie():
    recommender = ChartRecommender()
    data = [
        {"channel": "Online", "count": 500},
        {"channel": "In-Store", "count": 300},
        {"channel": "Phone", "count": 100},
    ]
    result = recommender.recommend("Sales distribution by channel", ["channel", "count"], data)
    assert result is not None
    assert result.chart_type == "pie"


def test_no_chart_for_single_row():
    recommender = ChartRecommender()
    data = [{"total_revenue": 50000}]
    result = recommender.recommend("Total revenue", ["total_revenue"], data)
    assert result is None


def test_no_chart_for_empty_data():
    recommender = ChartRecommender()
    result = recommender.recommend("Revenue by month", ["month", "revenue"], [])
    assert result is None


def test_chart_spec_has_required_fields():
    recommender = ChartRecommender()
    data = [
        {"region": "Northeast", "revenue": 10000},
        {"region": "Southeast", "revenue": 15000},
    ]
    result = recommender.recommend("Compare regions", ["region", "revenue"], data)
    assert result is not None
    assert result.title
    assert result.x_column
    assert result.y_column
