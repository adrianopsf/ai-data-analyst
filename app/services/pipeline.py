"""Pipeline — orchestrates the full question-to-answer flow."""

import logging

from sqlalchemy.engine import Engine

from app.llm.client import LLMClient
from app.schemas.api import AnalysisResponse
from app.skills.chart_recommender import ChartRecommender
from app.skills.insight_analyst import InsightAnalyst
from app.skills.kpi_explainer import KPIExplainer
from app.skills.query_executor import QueryExecutionError, QueryExecutor
from app.skills.report_builder import ReportBuilder
from app.skills.schema_inspector import SchemaInspector
from app.skills.sql_generator import SQLGenerator
from app.skills.sql_validator import SQLValidationError, SQLValidator

logger = logging.getLogger("ai_data_analyst")


class AnalysisPipeline:
    """Orchestrates the full natural-language-to-analysis pipeline.

    Flow:
        1. SchemaInspector  → read schema context
        2. SQLGenerator     → question → SQL
        3. SQLValidator      → validate SQL safety
        4. QueryExecutor     → execute SQL
        5. InsightAnalyst    → interpret results
        6. ChartRecommender  → suggest visualization
        7. KPIExplainer      → compute KPIs
        8. ReportBuilder     → assemble final response
    """

    def __init__(self, engine: Engine, llm: LLMClient):
        self.schema_inspector = SchemaInspector(engine)
        self.sql_generator = SQLGenerator(llm)
        self.sql_validator = SQLValidator()
        self.query_executor = QueryExecutor(engine)
        self.insight_analyst = InsightAnalyst(llm)
        self.chart_recommender = ChartRecommender()
        self.kpi_explainer = KPIExplainer(engine)
        self.report_builder = ReportBuilder()

        # Cache schema context (doesn't change at runtime)
        self._schema_context: str | None = None

    @property
    def schema_context(self) -> str:
        if self._schema_context is None:
            self._schema_context = self.schema_inspector.get_schema_prompt()
        return self._schema_context

    def run(self, question: str) -> AnalysisResponse:
        """Execute the full analysis pipeline for a natural language question."""
        logger.info("Pipeline started for: %s", question[:100])

        # Step 1: Generate SQL
        try:
            sql = self.sql_generator.generate(question, self.schema_context)
        except Exception as e:
            logger.error("SQL generation failed: %s", e)
            return self.report_builder.build_error(question, f"Failed to generate SQL: {e}")

        # Step 2: Validate SQL
        try:
            sql = self.sql_validator.validate(sql)
        except SQLValidationError as e:
            logger.warning("SQL validation failed: %s", e)
            return self.report_builder.build_error(question, f"SQL validation failed: {e}")

        # Step 3: Execute query
        try:
            data = self.query_executor.execute(sql)
        except QueryExecutionError as e:
            logger.error("Query execution failed: %s", e)
            return self.report_builder.build_error(question, f"Query execution failed: {e}")

        # Step 4: Generate insights
        try:
            insights = self.insight_analyst.analyze(question, sql, data)
        except Exception as e:
            logger.error("Insight analysis failed: %s", e)
            insights = {"summary": f"Query returned {len(data)} rows.", "insights": [], "possible_causes": []}

        # Step 5: Recommend chart
        columns = list(data[0].keys()) if data else []
        chart = self.chart_recommender.recommend(question, columns, data)

        # Step 6: Compute KPIs
        kpis = self.kpi_explainer.compute_kpis(question, data)

        # Step 7: Build final report
        response = self.report_builder.build(
            question=question,
            sql_query=sql,
            data=data,
            insights=insights,
            kpis=kpis,
            chart=chart,
        )

        logger.info("Pipeline completed: %d rows, %d KPIs, chart=%s", len(data), len(kpis), chart is not None)
        return response
