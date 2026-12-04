"""NEXBANK AI - Streamlit entrypoint."""

from __future__ import annotations

import streamlit as st

from components.layout import init_page
from components.style import page_header
from components.metrics import kpi_row
from components.charts import spending_trend_chart, category_donut, income_expense_bar
from services.analytics_service import get_kpis, get_monthly_summary, get_category_spending
from utils.helpers import synthetic_data_notice


df, account = init_page("NEXBANK AI", icon="🏦")

page_header(
    "NEXBANK AI Overview",
    "A modern AI-powered banking copilot for understanding your demo finances, spending patterns, and insights.",
)

kpis = get_kpis(df, account.get("starting_balance", 0.0))
kpi_row(kpis)

monthly = get_monthly_summary(df)
cat = get_category_spending(df)

col1, col2 = st.columns([2, 1])
with col1:
    st.plotly_chart(spending_trend_chart(monthly), use_container_width=True)
with col2:
    st.plotly_chart(category_donut(cat.head(8)), use_container_width=True)

st.plotly_chart(income_expense_bar(monthly.tail(6)), use_container_width=True)

st.markdown("### Recent Transactions")
recent = df.sort_values("date", ascending=False).head(10).copy()
if not recent.empty:
    recent["date"] = recent["date"].dt.strftime("%Y-%m-%d")
    recent["amount_display"] = recent.apply(
        lambda r: f"+${r['amount']:,.2f}" if r["transaction_type"] == "income" else f"-${r['amount']:,.2f}", axis=1
    )
    st.dataframe(
        recent[["date", "description", "category", "amount_display", "merchant", "payment_method"]]
        .rename(columns={"amount_display": "amount"}),
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info("No transactions available. Go to Settings to regenerate synthetic demo data.")

synthetic_data_notice()
