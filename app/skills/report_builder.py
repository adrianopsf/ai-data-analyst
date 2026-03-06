"""Report Builder — assembles the final structured response for the user."""

import logging

from app.schemas.api import AnalysisResponse, ChartSpec, KPI

logger = logging.getLogger("ai_data_analyst")


class ReportBuilder:
    """Combines all analysis outputs into a unified response."""

    def build(
        self,
        question: str,
        sql_query: str,
        data: list[dict],
        insights: dict,
        kpis: list[KPI],
        chart: ChartSpec | None,
    ) -> AnalysisResponse:
        """Build the final analysis response."""
        summary = insights.get("summary", "Analysis complete.")
        insight_list = insights.get("insights", [])
        causes = insights.get("possible_causes", [])

        # Merge insights and causes into a flat insights list
        all_insights = list(insight_list)
        if causes:
            all_insights.append("--- Possible causes ---")
            all_insights.extend(causes)

        return AnalysisResponse(
            question=question,
            sql_query=sql_query,
            data=data[:100],  # Limit data sent to client
            summary=summary,
            insights=all_insights,
            kpis=kpis,
            chart=chart,
            row_count=len(data),
        )

    def build_error(self, question: str, error: str) -> AnalysisResponse:
        """Build an error response."""
        return AnalysisResponse(
            question=question,
            sql_query="",
            data=[],
            summary=f"An error occurred while processing your question: {error}",
            error=error,
        )
