"""Streamlit frontend for the AI Data Analyst."""

import json
import os

import httpx
import pandas as pd
import plotly.express as px
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Data Analyst", page_icon="📊", layout="wide")

st.title("📊 AI Data Analyst")
st.caption("Ask natural language questions about your CRM sales data")

# Sidebar
with st.sidebar:
    st.header("About")
    st.markdown(
        "This tool uses AI to convert your questions into SQL, "
        "execute them against a CRM database, and provide insights."
    )

    st.header("Example Questions")
    examples = [
        "What was the total revenue in 2024?",
        "Which are the top 5 products by revenue?",
        "Compare sales in January vs February",
        "Which customers are inactive for over 90 days?",
        "What is the revenue breakdown by region?",
        "Which category had the highest growth?",
        "What is the average ticket by sales channel?",
        "Which products have high volume but low revenue?",
    ]
    for ex in examples:
        if st.button(ex, key=ex):
            st.session_state["question"] = ex

    st.divider()
    # Health check
    try:
        resp = httpx.get(f"{API_URL}/api/v1/health", timeout=5)
        health = resp.json()
        st.success(f"API: {health['status']}")
        st.info(f"Tables: {', '.join(health['tables'])}")
    except Exception:
        st.error("API not reachable")

# Main input
question = st.text_input(
    "Ask a question about the data:",
    value=st.session_state.get("question", ""),
    placeholder="e.g., What was the total revenue last month?",
)

if st.button("Analyze", type="primary") and question:
    with st.spinner("Analyzing..."):
        try:
            resp = httpx.post(
                f"{API_URL}/api/v1/ask",
                json={"question": question},
                timeout=60,
            )
            resp.raise_for_status()
            result = resp.json()
        except httpx.HTTPStatusError as e:
            st.error(f"API error: {e.response.text}")
            st.stop()
        except Exception as e:
            st.error(f"Connection error: {e}")
            st.stop()

    # Display results
    if result.get("error"):
        st.error(result["error"])
    else:
        # Summary
        st.header("Answer")
        st.markdown(result["summary"])

        # KPIs
        if result.get("kpis"):
            st.subheader("Key Metrics")
            cols = st.columns(min(len(result["kpis"]), 4))
            for i, kpi in enumerate(result["kpis"]):
                with cols[i % len(cols)]:
                    st.metric(
                        label=kpi["name"],
                        value=kpi["value"],
                        delta=kpi.get("change") or None,
                    )

        # Chart
        if result.get("chart") and result.get("data"):
            st.subheader("Visualization")
            chart = result["chart"]
            df = pd.DataFrame(result["data"])

            chart_type = chart["chart_type"]
            try:
                if chart_type == "bar":
                    fig = px.bar(df, x=chart["x_column"], y=chart["y_column"], title=chart["title"])
                elif chart_type == "hbar":
                    fig = px.bar(df, x=chart["y_column"], y=chart["x_column"], title=chart["title"], orientation="h")
                elif chart_type == "line":
                    fig = px.line(df, x=chart["x_column"], y=chart["y_column"], title=chart["title"], markers=True)
                elif chart_type == "pie":
                    fig = px.pie(df, names=chart["x_column"], values=chart["y_column"], title=chart["title"])
                elif chart_type == "scatter":
                    fig = px.scatter(df, x=chart["x_column"], y=chart["y_column"], title=chart["title"])
                else:
                    fig = px.bar(df, x=chart["x_column"], y=chart["y_column"], title=chart["title"])

                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not render chart: {e}")

        # Insights
        if result.get("insights"):
            st.subheader("Insights")
            for insight in result["insights"]:
                if insight.startswith("---"):
                    st.markdown(f"**{insight.strip('- ')}**")
                else:
                    st.markdown(f"- {insight}")

        # Data table
        if result.get("data"):
            st.subheader(f"Data ({result.get('row_count', len(result['data']))} rows)")
            st.dataframe(pd.DataFrame(result["data"]), use_container_width=True)

        # SQL
        with st.expander("View SQL Query"):
            st.code(result["sql_query"], language="sql")
