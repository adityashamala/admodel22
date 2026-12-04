"""Metric UI components."""

from __future__ import annotations

import streamlit as st

from utils.helpers import format_currency, format_pct


def kpi_row(kpis: dict) -> None:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Demo Balance", format_currency(kpis.get("total_balance", 0.0)))
    with c2:
        st.metric("Monthly Income", format_currency(kpis.get("monthly_income", 0.0)))
    with c3:
        st.metric("Monthly Expenses", format_currency(kpis.get("monthly_expenses", 0.0)))
    with c4:
        savings = kpis.get("monthly_savings", 0.0)
        pct = kpis.get("savings_pct", 0.0)
        st.metric("Monthly Savings", format_currency(savings), delta=format_pct(pct))
