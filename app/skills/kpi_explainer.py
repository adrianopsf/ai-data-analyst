"""KPI Explainer — calculates and explains key performance indicators from data."""

import logging
from datetime import date

from sqlalchemy import func, text
from sqlalchemy.engine import Engine

from app.db.models import Customer, Sale
from app.schemas.api import KPI

logger = logging.getLogger("ai_data_analyst")


class KPIExplainer:
    """Calculates KPIs directly from the database and explains trends."""

    def __init__(self, engine: Engine):
        self.engine = engine

    def compute_kpis(self, question: str, data: list[dict]) -> list[KPI]:
        """Compute relevant KPIs based on the question context and query results."""
        question_lower = question.lower()
        kpis: list[KPI] = []

        # Always try to extract KPIs from the query results first
        kpis.extend(self._extract_from_data(data))

        # Add contextual KPIs based on question keywords
        if any(kw in question_lower for kw in ("revenue", "receita", "total", "vendas", "sales")):
            kpis.extend(self._revenue_kpis())

        if any(kw in question_lower for kw in ("ticket", "average", "média")):
            kpis.extend(self._ticket_kpis())

        if any(kw in question_lower for kw in ("customer", "cliente", "inactive", "inativo", "churn")):
            kpis.extend(self._customer_kpis())

        # Deduplicate by name
        seen = set()
        unique_kpis = []
        for kpi in kpis:
            if kpi.name not in seen:
                seen.add(kpi.name)
                unique_kpis.append(kpi)

        return unique_kpis[:8]  # Cap at 8 KPIs

    def _extract_from_data(self, data: list[dict]) -> list[KPI]:
        """Extract KPIs directly from query result data."""
        kpis = []
        if not data:
            return kpis

        # If single row with numeric values, treat each as a KPI
        if len(data) == 1:
            row = data[0]
            for key, value in row.items():
                if isinstance(value, (int, float)):
                    formatted = f"${value:,.2f}" if "amount" in key or "revenue" in key else f"{value:,.2f}"
                    kpis.append(KPI(name=key.replace("_", " ").title(), value=formatted))

        return kpis

    def _revenue_kpis(self) -> list[KPI]:
        """Calculate revenue-related KPIs."""
        kpis = []
        try:
            with self.engine.connect() as conn:
                # Total revenue
                result = conn.execute(
                    text("SELECT SUM(total_amount) as total FROM sales WHERE order_status = 'Completed'")
                )
                total = result.scalar() or 0
                kpis.append(KPI(
                    name="Total Revenue",
                    value=f"${total:,.2f}",
                    interpretation="Total revenue from completed orders",
                ))

                # Orders count
                result = conn.execute(text("SELECT COUNT(*) FROM sales WHERE order_status = 'Completed'"))
                count = result.scalar() or 0
                kpis.append(KPI(
                    name="Total Orders",
                    value=f"{count:,}",
                    interpretation="Number of completed orders",
                ))

                # Average order value
                if count > 0:
                    avg = total / count
                    kpis.append(KPI(
                        name="Average Order Value",
                        value=f"${avg:,.2f}",
                        interpretation="Average revenue per completed order",
                    ))

        except Exception as e:
            logger.error("Failed to compute revenue KPIs: %s", e)

        return kpis

    def _ticket_kpis(self) -> list[KPI]:
        """Calculate ticket-related KPIs."""
        kpis = []
        try:
            with self.engine.connect() as conn:
                result = conn.execute(
                    text("""
                        SELECT
                            AVG(total_amount) as avg_ticket,
                            MIN(total_amount) as min_ticket,
                            MAX(total_amount) as max_ticket
                        FROM sales
                        WHERE order_status = 'Completed'
                    """)
                )
                row = result.fetchone()
                if row:
                    kpis.append(KPI(name="Average Ticket", value=f"${row[0]:,.2f}"))
                    kpis.append(KPI(name="Min Ticket", value=f"${row[1]:,.2f}"))
                    kpis.append(KPI(name="Max Ticket", value=f"${row[2]:,.2f}"))

        except Exception as e:
            logger.error("Failed to compute ticket KPIs: %s", e)

        return kpis

    def _customer_kpis(self) -> list[KPI]:
        """Calculate customer-related KPIs."""
        kpis = []
        try:
            with self.engine.connect() as conn:
                # Total customers
                result = conn.execute(text("SELECT COUNT(*) FROM customers"))
                total = result.scalar() or 0
                kpis.append(KPI(name="Total Customers", value=f"{total:,}"))

                # Active customers
                result = conn.execute(text("SELECT COUNT(*) FROM customers WHERE is_active = true"))
                active = result.scalar() or 0
                kpis.append(KPI(
                    name="Active Customers",
                    value=f"{active:,}",
                    change=f"{active / total * 100:.1f}% of total" if total > 0 else "",
                ))

                # Customers with purchases in last 90 days
                result = conn.execute(
                    text("""
                        SELECT COUNT(DISTINCT customer_id)
                        FROM sales
                        WHERE order_date >= (SELECT MAX(order_date) FROM sales) - 90
                    """)
                )
                recent = result.scalar() or 0
                kpis.append(KPI(
                    name="Recent Buyers (90d)",
                    value=f"{recent:,}",
                    interpretation=f"{recent / total * 100:.1f}% of all customers bought recently" if total > 0 else "",
                ))

        except Exception as e:
            logger.error("Failed to compute customer KPIs: %s", e)

        return kpis
