"""Transactions explorer page."""

from __future__ import annotations

import io

import pandas as pd
import streamlit as st

from components.layout import init_page
from components.style import page_header
from services.analytics_service import filter_transactions, normalize_transactions
from database.db import replace_transactions, load_transactions
from utils.helpers import synthetic_data_notice, safe_error_message


REQUIRED_COLS = [
    "transaction_id", "date", "description", "category", "amount",
    "transaction_type", "merchant", "payment_method"
]
VALID_TYPES = {"income", "expense"}


def validate_upload(file) -> pd.DataFrame:
    name = (file.name or "").lower()
    if not name.endswith(".csv"):
        raise ValueError("Only CSV files are supported.")
    raw = file.getvalue()
    if len(raw) > 5 * 1024 * 1024:
        raise ValueError("File too large. Please upload a CSV under 5 MB.")
    try:
        df = pd.read_csv(io.BytesIO(raw))
    except Exception as e:
        raise ValueError(f"Could not read CSV: {type(e).__name__}") from e

    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")

    df = df[REQUIRED_COLS].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["transaction_type"] = df["transaction_type"].astype(str).str.lower().str.strip()
    df["category"] = df["category"].astype(str).str.strip()
    df["description"] = df["description"].astype(str).str.strip()
    df["merchant"] = df["merchant"].astype(str).str.strip()
    df["payment_method"] = df["payment_method"].astype(str).str.strip()
    df["transaction_id"] = df["transaction_id"].astype(str).str.strip()

    if df["transaction_id"].eq("").any():
        raise ValueError("transaction_id cannot be empty.")
    if df["date"].isna().any():
        raise ValueError("Invalid date values found. Use YYYY-MM-DD or parseable dates.")
    if df["amount"].isna().any() or (df["amount"] < 0).any():
        raise ValueError("amount must be a non-negative number.")
    if ~df["transaction_type"].isin(VALID_TYPES).all():
        raise ValueError("transaction_type must be 'income' or 'expense'.")
    if df["description"].eq("").any() or df["category"].eq("").any():
        raise ValueError("description and category cannot be empty.")
    return df


df, _account = init_page("Transactions", icon="💳")
page_header("Transactions", "Search, filter, upload, and export your synthetic transaction data.")

with st.expander("Upload CSV transactions", expanded=False):
    st.caption("Required columns: " + ", ".join(REQUIRED_COLS))
    up = st.file_uploader("Upload a CSV file", type=["csv"])
    if up is not None:
        try:
            new_df = validate_upload(up)
            st.success(f"Validated {len(new_df)} rows.")
            st.dataframe(new_df.head(10), use_container_width=True, hide_index=True)
            col_a, col_b = st.columns(2)
            if col_a.button("Replace demo data with uploaded CSV", type="primary"):
                replace_transactions(new_df)
                st.success("Transactions replaced. Refreshing...")
                st.rerun()
            if col_b.button("Append uploaded CSV to demo data"):
                current = load_transactions()
                merged = pd.concat([current, new_df], ignore_index=True)
                merged = normalize_transactions(merged).drop_duplicates(subset=["transaction_id"])
                replace_transactions(merged)
                st.success("Transactions appended. Refreshing...")
                st.rerun()
        except Exception as e:
            st.error(safe_error_message(e, "Upload validation failed"))

# Filters
df = load_transactions()
if df.empty:
    st.warning("No transaction data available.")
    synthetic_data_notice()
    st.stop()

st.markdown("### Filters")
f1, f2, f3, f4 = st.columns([1.2, 1, 1.3, 1.6])
cats = ["All"] + sorted(df["category"].dropna().unique().tolist())
types = ["All", "income", "expense"]
with f1:
    category = st.selectbox("Category", cats)
with f2:
    tx_type = st.selectbox("Type", types)
with f3:
    min_d, max_d = df["date"].min().date(), df["date"].max().date()
    date_range = st.date_input("Date range", value=(min_d, max_d), min_value=min_d, max_value=max_d)
with f4:
    search = st.text_input("Search description/merchant/category")

start_date = date_range[0] if isinstance(date_range, (list, tuple)) and len(date_range) > 0 else None
end_date = date_range[1] if isinstance(date_range, (list, tuple)) and len(date_range) > 1 else start_date

filtered = filter_transactions(df, category=category, tx_type=tx_type, start_date=start_date, end_date=end_date, search=search)

income_total = float(filtered.loc[filtered["transaction_type"] == "income", "amount"].sum())
expense_total = float(filtered.loc[filtered["transaction_type"] == "expense", "amount"].sum())
m1, m2, m3 = st.columns(3)
m1.metric("Filtered Income", f"${income_total:,.2f}")
m2.metric("Filtered Expenses", f"${expense_total:,.2f}")
m3.metric("Transactions", f"{len(filtered):,}")

display = filtered.copy()
display["date"] = display["date"].dt.strftime("%Y-%m-%d")
display["amount"] = display.apply(
    lambda r: f"+${r['amount']:,.2f}" if r["transaction_type"] == "income" else f"-${r['amount']:,.2f}", axis=1
)
st.dataframe(display[REQUIRED_COLS], use_container_width=True, hide_index=True)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Export filtered results (CSV)", data=csv, file_name="nexbank_filtered_transactions.csv", mime="text/csv")

synthetic_data_notice()
