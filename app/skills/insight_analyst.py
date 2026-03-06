"""Insight Analyst — interprets query results and generates human-readable insights."""

import json
import logging

from app.llm.client import LLMClient

logger = logging.getLogger("ai_data_analyst")

SYSTEM_PROMPT = """You are a senior data analyst. Given a user question, SQL query, and the query results, provide a clear analysis.

Your response must be valid JSON with this structure:
{
  "summary": "A concise 1-3 sentence answer to the question",
  "insights": ["insight 1", "insight 2", ...],
  "possible_causes": ["cause 1", "cause 2", ...]
}

RULES:
1. Start the summary with a direct answer to the question.
2. Use specific numbers from the data.
3. Format currency values with $ and commas (e.g., $1,234.56).
4. Format percentages with 1-2 decimal places.
5. In insights, highlight notable patterns, outliers, or trends.
6. In possible_causes, suggest business reasons for the observed data (e.g., seasonality, promotions, market trends).
7. If the data is empty, say so clearly and suggest possible reasons.
8. Keep it concise and actionable.
9. Max 5 insights and 3 possible causes.
10. Return ONLY the JSON, nothing else."""


class InsightAnalyst:
    """Generates analytical insights from query results using LLM."""

    def __init__(self, llm: LLMClient):
        self.llm = llm

    def analyze(self, question: str, sql: str, data: list[dict]) -> dict:
        """Analyze query results and return structured insights."""
        # Limit data sent to LLM to avoid token overflow
        sample = data[:50] if len(data) > 50 else data

        user_message = f"""Question: {question}

SQL Query: {sql}

Results ({len(data)} rows total, showing first {len(sample)}):
{json.dumps(sample, default=str, indent=2)}

Analyze these results:"""

        logger.info("Generating insights for: %s", question[:80])

        try:
            result = self.llm.chat_json(SYSTEM_PROMPT, user_message)
            return {
                "summary": result.get("summary", "No summary available."),
                "insights": result.get("insights", []),
                "possible_causes": result.get("possible_causes", []),
            }
        except Exception as e:
            logger.error("Insight generation failed: %s", e)
            return self._fallback_analysis(data)

    def _fallback_analysis(self, data: list[dict]) -> dict:
        """Provide basic analysis when LLM fails."""
        if not data:
            return {
                "summary": "The query returned no results.",
                "insights": [],
                "possible_causes": ["The filter criteria may be too restrictive."],
            }

        return {
            "summary": f"The query returned {len(data)} rows of data.",
            "insights": [f"Dataset contains {len(data)} records with {len(data[0])} columns."],
            "possible_causes": [],
        }
