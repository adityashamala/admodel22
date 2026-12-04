"""Analytics computations for NEXBANK AI. All numeric answers should come from here."""

from __future__ import annotations

import pandas as pd
import numpy as np


REQUIRED_COLS = [
    "transaction_id", "date", "description", "category", "amount",
    "transaction_type", "merchant", "payment_method"
]


def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame(columns=REQUIRED_COLS)
    out = df.copy()
    for c in REQUIRED_COLS:
        if c not in out.columns:
            out[c] = np.nan
    out["date"] = pd.to_datetime(out["date"], errors="coerce")
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce").fillna(0.0)
    out["transaction_type"] = out["transaction_type"].astype(str).str.lower().str.strip()
    out["category"] = out["category"].astype(str).str.strip()
    out["description"] = out["description"].astype(str).str.strip()
    out["merchant"] = out["merchant"].astype(str).str.strip()
    out["payment_method"] = out["payment_method"].astype(str).str.strip()
    out = out.dropna(subset=["date"])
    return out


def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    df = normalize_transactions(df)
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expenses", "net"])
    tmp = df.copy()
    tmp["month"] = tmp["date"].dt.to_period("M").dt.to_timestamp()
    summary = tmp.pivot_table(
        index="month",
        columns="transaction_type",
        values="amount",
        aggfunc="sum",
        fill_value=0.0,
    ).reset_index()
    if "income" not in summary.columns:
        summary["income"] = 0.0
    if "expense" not in summary.columns:
        summary["expenses"] = summary.get("expense", 0.0)
    else:
        summary["expenses"] = summary["expense"]
    summary["income"] = pd.to_numeric(summary["income"], errors="coerce").fillna(0.0)
    summary["expenses"] = pd.to_numeric(summary["expenses"], errors="coerce").fillna(0.0)
    summary["net"] = summary["income"] - summary["expenses"]
    return summary[["month", "income", "expenses", "net"]].sort_values("month")


def get_kpis(df: pd.DataFrame, starting_balance: float = 0.0) -> dict:
    df = normalize_transactions(df)
    monthly = get_monthly_summary(df)
    total_income = float(df.loc[df["transaction_type"] == "income", "amount"].sum()) if not df.empty else 0.0
    total_expenses = float(df.loc[df["transaction_type"] == "expense", "amount"].sum()) if not df.empty else 0.0
    current_balance = float(starting_balance + total_income - total_expenses)

    current_month = pd.Timestamp.now().to_period("M").to_timestamp()
    if not monthly.empty and current_month in set(monthly["month"]):
        cm = monthly[monthly["month"] == current_month].iloc[0]
    elif not monthly.empty:
        cm = monthly.iloc[-1]
    else:
        cm = {"income": 0.0, "expenses": 0.0, "net": 0.0}

    monthly_income = float(cm["income"])
    monthly_expenses = float(cm["expenses"])
    monthly_savings = float(cm["net"])
    savings_pct = (monthly_savings / monthly_income * 100) if monthly_income > 0 else 0.0
    return {
        "total_balance": current_balance,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_savings": monthly_savings,
        "savings_pct": savings_pct,
        "total_income": total_income,
        "total_expenses": total_expenses,
    }


def get_category_spending(df: pd.DataFrame, transaction_type: str = "expense") -> pd.DataFrame:
    df = normalize_transactions(df)
    if df.empty:
        return pd.DataFrame(columns=["category", "amount"])
    filtered = df[df["transaction_type"] == transaction_type]
    out = filtered.groupby("category", as_index=False)["amount"].sum().sort_values("amount", ascending=False)
    return out


def get_spending_insights(df: pd.DataFrame) -> dict:
    df = normalize_transactions(df)
    expenses = df[df["transaction_type"] == "expense"].copy()
    if expenses.empty:
        return {
            "top_category": None,
            "top_category_amount": 0.0,
            "avg_daily_spend": 0.0,
            "monthly_trend": pd.DataFrame(),
            "unusual_increases": [],
            "recurring_expenses": pd.DataFrame(),
            "savings_opportunities": [],
            "month_comparison": None,
        }

    cat = get_category_spending(df, "expense")
    top_category = cat.iloc[0]["category"] if not cat.empty else None
    top_category_amount = float(cat.iloc[0]["amount"]) if not cat.empty else 0.0

    daily = expenses.groupby(expenses["date"].dt.date)["amount"].sum()
    avg_daily_spend = float(daily.mean()) if not daily.empty else 0.0

    monthly = get_monthly_summary(df)

    # Unusual increases: category month-over-month > 40% and >= $100 increase
    exp = expenses.copy()
    exp["month"] = exp["date"].dt.to_period("M").dt.to_timestamp()
    cat_month = exp.groupby(["month", "category"], as_index=False)["amount"].sum().sort_values(["category", "month"])
    unusual = []
    for category, grp in cat_month.groupby("category"):
        grp = grp.sort_values("month")
        if len(grp) < 2:
            continue
        prev, curr = grp.iloc[-2], grp.iloc[-1]
        prev_amt, curr_amt = float(prev["amount"]), float(curr["amount"])
        delta = curr_amt - prev_amt
        pct = (delta / prev_amt * 100) if prev_amt > 0 else 0
        if delta >= 100 and pct >= 40:
            unusual.append({
                "category": category,
                "previous_month": prev["month"].strftime("%b %Y"),
                "current_month": curr["month"].strftime("%b %Y"),
                "previous_amount": prev_amt,
                "current_amount": curr_amt,
                "increase_pct": pct,
                "increase_amount": delta,
            })
    unusual = sorted(unusual, key=lambda x: x["increase_amount"], reverse=True)[:5]

    # Recurring expenses: same merchant+category appears in >=3 distinct months with similar amounts
    rec = expenses.copy()
    rec["month"] = rec["date"].dt.to_period("M")
    grouped = rec.groupby(["merchant", "category"]).agg(
        months=("month", "nunique"),
        count=("transaction_id", "count"),
        avg_amount=("amount", "mean"),
        std_amount=("amount", "std"),
        last_date=("date", "max"),
    ).reset_index()
    grouped["std_amount"] = grouped["std_amount"].fillna(0.0)
    recurring = grouped[
        (grouped["months"] >= 3) &
        ((grouped["std_amount"] / grouped["avg_amount"].replace(0, np.nan)).fillna(0) <= 0.35)
    ].sort_values(["avg_amount", "months"], ascending=[False, False]).head(8)

    # Savings opportunities: top discretionary categories > 15% of expense total
    total_exp = float(expenses["amount"].sum())
    discretionary = {"Food", "Shopping", "Entertainment", "Other"}
    opportunities = []
    for _, row in cat.iterrows():
        share = (float(row["amount"]) / total_exp * 100) if total_exp else 0
        if row["category"] in discretionary and share >= 10:
            opportunities.append({
                "category": row["category"],
                "amount": float(row["amount"]),
                "share_pct": share,
                "suggestion": f"Consider reducing {row['category']} by 10% to save about {float(row['amount']) * 0.10:,.2f}.",
            })

    month_comparison = None
    if len(monthly) >= 2:
        prev, curr = monthly.iloc[-2], monthly.iloc[-1]
        month_comparison = {
            "previous_month": prev["month"].strftime("%b %Y"),
            "current_month": curr["month"].strftime("%b %Y"),
            "expense_change": float(curr["expenses"] - prev["expenses"]),
            "expense_change_pct": float((curr["expenses"] - prev["expenses"]) / prev["expenses"] * 100) if prev["expenses"] else 0.0,
            "income_change": float(curr["income"] - prev["income"]),
        }

    return {
        "top_category": top_category,
        "top_category_amount": top_category_amount,
        "avg_daily_spend": avg_daily_spend,
        "monthly_trend": monthly,
        "unusual_increases": unusual,
        "recurring_expenses": recurring,
        "savings_opportunities": opportunities,
        "month_comparison": month_comparison,
    }


def filter_transactions(
    df: pd.DataFrame,
    category: str | None = None,
    tx_type: str | None = None,
    start_date=None,
    end_date=None,
    search: str | None = None,
) -> pd.DataFrame:
    df = normalize_transactions(df)
    out = df.copy()
    if category and category != "All":
        out = out[out["category"] == category]
    if tx_type and tx_type != "All":
        out = out[out["transaction_type"] == tx_type.lower()]
    if start_date is not None:
        out = out[out["date"] >= pd.to_datetime(start_date)]
    if end_date is not None:
        out = out[out["date"] <= pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)]
    if search:
        s = search.lower().strip()
        mask = (
            out["description"].str.lower().str.contains(s, na=False) |
            out["merchant"].str.lower().str.contains(s, na=False) |
            out["category"].str.lower().str.contains(s, na=False)
        )
        out = out[mask]
    return out.sort_values("date", ascending=False)


def summarize_for_llm(df: pd.DataFrame, starting_balance: float = 0.0) -> dict:
    """Compact, grounded summary for LLM prompts. No unnecessary raw PII."""
    df = normalize_transactions(df)
    kpis = get_kpis(df, starting_balance)
    insights = get_spending_insights(df)
    monthly = insights["monthly_trend"].tail(6)
    cat = get_category_spending(df).head(8)
    recent = df.sort_values("date", ascending=False).head(8)[
        ["date", "description", "category", "amount", "transaction_type", "merchant"]
    ].copy()
    recent["date"] = recent["date"].dt.strftime("%Y-%m-%d")
    return {
        "kpis": kpis,
        "monthly": monthly.assign(month=monthly["month"].dt.strftime("%Y-%m")) .to_dict(orient="records") if not monthly.empty else [],
        "top_categories": cat.to_dict(orient="records"),
        "recent_transactions": recent.to_dict(orient="records"),
        "unusual_increases": insights["unusual_increases"],
        "month_comparison": insights["month_comparison"],
        "top_category": insights["top_category"],
        "avg_daily_spend": insights["avg_daily_spend"],
    }
