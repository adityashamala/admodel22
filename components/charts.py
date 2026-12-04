"""Plotly chart components."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#e6edf7"),
    margin=dict(l=20, r=20, t=40, b=20),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#cbd5e1")),
)
ACCENT = "#2dd4bf"
ACCENT2 = "#22c55e"
MUTED = "#94a3b8"
GRID = "rgba(148,163,184,0.12)"


def _style(fig: go.Figure, title: str = "") -> go.Figure:
    fig.update_layout(**PLOT_LAYOUT, title=dict(text=title, x=0.01, font=dict(size=16, color="#e6edf7")))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID)
    return fig


def spending_trend_chart(monthly: pd.DataFrame) -> go.Figure:
    if monthly.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False, font=dict(color=MUTED))
        return _style(fig, "Spending Trend")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["expenses"], mode="lines+markers", name="Expenses",
        line=dict(color="#fb7185", width=3), marker=dict(size=7),
        fill="tozeroy", fillcolor="rgba(251,113,133,0.08)"
    ))
    fig.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["income"], mode="lines+markers", name="Income",
        line=dict(color=ACCENT2, width=3), marker=dict(size=7),
    ))
    fig.update_yaxes(tickprefix="$")
    return _style(fig, "Income vs Expenses Trend")


def category_donut(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No expense data", showarrow=False, font=dict(color=MUTED))
        return _style(fig, "Category Spending")
    fig = px.pie(df, values="amount", names="category", hole=0.58,
                 color_discrete_sequence=px.colors.qualitative.Set3)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(**PLOT_LAYOUT, title=dict(text="Category Spending Breakdown", x=0.01, font=dict(size=16, color="#e6edf7")))
    return fig


def income_expense_bar(monthly: pd.DataFrame) -> go.Figure:
    if monthly.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", showarrow=False, font=dict(color=MUTED))
        return _style(fig, "Monthly Comparison")
    m = monthly.copy()
    m["month_label"] = m["month"].dt.strftime("%b %Y")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=m["month_label"], y=m["income"], name="Income", marker_color=ACCENT2))
    fig.add_trace(go.Bar(x=m["month_label"], y=m["expenses"], name="Expenses", marker_color="#fb7185"))
    fig.update_layout(barmode="group")
    fig.update_yaxes(tickprefix="$")
    return _style(fig, "Income vs Expenses")


def daily_spend_chart(df: pd.DataFrame) -> go.Figure:
    expenses = df[df["transaction_type"] == "expense"].copy() if not df.empty else df
    if expenses.empty:
        fig = go.Figure()
        fig.add_annotation(text="No expense data", showarrow=False, font=dict(color=MUTED))
        return _style(fig, "Daily Spending")
    daily = expenses.groupby(expenses["date"].dt.date)["amount"].sum().reset_index()
    daily.columns = ["date", "amount"]
    fig = px.area(daily, x="date", y="amount")
    fig.update_traces(line_color=ACCENT, fillcolor="rgba(45,212,191,0.12)")
    fig.update_yaxes(tickprefix="$")
    return _style(fig, "Daily Spending Pattern")


def anomaly_scatter(df: pd.DataFrame) -> go.Figure:
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No transactions to display", showarrow=False, font=dict(color=MUTED))
        return _style(fig, "Transaction Amounts")
    plot_df = df.copy()
    plot_df["is_anomaly"] = plot_df.get("anomaly_flag", False)
    color_map = {True: "#fb7185", False: "#2dd4bf"}
    fig = px.scatter(
        plot_df, x="date", y="amount", color="is_anomaly",
        hover_data=["merchant", "category", "description"],
        color_discrete_map=color_map,
        labels={"is_anomaly": "Flagged"},
    )
    fig.update_yaxes(tickprefix="$")
    return _style(fig, "Transaction Amounts & Flagged Anomalies")
