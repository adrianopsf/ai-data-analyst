"""Chart Recommender — identifies when to generate a chart and which type."""

import logging

from app.schemas.api import ChartSpec

logger = logging.getLogger("ai_data_analyst")

# Heuristics for chart type selection
TEMPORAL_KEYWORDS = {"month", "date", "year", "quarter", "week", "time", "trend", "evolution"}
RANKING_KEYWORDS = {"top", "best", "worst", "most", "least", "ranking", "highest", "lowest"}
DISTRIBUTION_KEYWORDS = {"distribution", "breakdown", "share", "proportion", "percentage", "split"}
COMPARISON_KEYWORDS = {"compare", "versus", "vs", "difference", "between"}


class ChartRecommender:
    """Recommends chart type and prepares chart specification based on query data."""

    def recommend(self, question: str, columns: list[str], data: list[dict]) -> ChartSpec | None:
        """Analyze question and data to recommend a chart. Returns None if no chart is needed."""
        if not data or len(data) < 2:
            return None

        if len(columns) < 2:
            return None

        question_lower = question.lower()

        chart_type = self._detect_chart_type(question_lower, columns, data)
        if not chart_type:
            return None

        x_col, y_col = self._pick_axes(columns, data, chart_type)
        title = self._generate_title(question, chart_type)

        spec = ChartSpec(
            chart_type=chart_type,
            title=title,
            x_column=x_col,
            y_column=y_col,
            x_label=x_col.replace("_", " ").title(),
            y_label=y_col.replace("_", " ").title(),
        )

        logger.info("Recommended chart: %s (%s vs %s)", chart_type, x_col, y_col)
        return spec

    def _detect_chart_type(self, question: str, columns: list[str], data: list[dict]) -> str | None:
        """Determine the best chart type based on question and data characteristics."""
        col_lower = {c.lower() for c in columns}

        # Temporal data -> line chart
        has_temporal = any(
            kw in c for c in col_lower for kw in ("date", "month", "year", "quarter", "week")
        )
        if has_temporal and any(kw in question for kw in TEMPORAL_KEYWORDS):
            return "line"
        if has_temporal and len(data) >= 3:
            return "line"

        # Distribution/share -> pie chart (only for small datasets)
        if any(kw in question for kw in DISTRIBUTION_KEYWORDS) and len(data) <= 8:
            return "pie"

        # Rankings -> horizontal bar
        if any(kw in question for kw in RANKING_KEYWORDS):
            return "hbar"

        # Comparison -> bar chart
        if any(kw in question for kw in COMPARISON_KEYWORDS):
            return "bar"

        # Default: if data has a categorical and a numeric column -> bar
        if self._has_categorical_and_numeric(columns, data):
            if len(data) <= 12:
                return "bar"
            return "hbar"

        return None

    def _has_categorical_and_numeric(self, columns: list[str], data: list[dict]) -> bool:
        """Check if data has at least one categorical and one numeric column."""
        if not data:
            return False
        row = data[0]
        has_cat = any(isinstance(row.get(c), str) for c in columns)
        has_num = any(isinstance(row.get(c), (int, float)) for c in columns)
        return has_cat and has_num

    def _pick_axes(self, columns: list[str], data: list[dict], chart_type: str) -> tuple[str, str]:
        """Select the best x and y columns."""
        if not data:
            return columns[0], columns[-1]

        row = data[0]
        categorical = [c for c in columns if isinstance(row.get(c), str)]
        numeric = [c for c in columns if isinstance(row.get(c), (int, float))]
        temporal = [c for c in columns if any(kw in c.lower() for kw in ("date", "month", "year", "quarter"))]

        if chart_type == "line" and temporal:
            x = temporal[0]
            y = numeric[0] if numeric else columns[-1]
        elif chart_type == "pie":
            x = categorical[0] if categorical else columns[0]
            y = numeric[0] if numeric else columns[-1]
        else:
            x = categorical[0] if categorical else columns[0]
            y = numeric[0] if numeric else columns[-1]

        return x, y

    def _generate_title(self, question: str, chart_type: str) -> str:
        """Generate a concise chart title from the question."""
        # Truncate long questions
        title = question.rstrip("?").strip()
        if len(title) > 60:
            title = title[:57] + "..."
        return title
