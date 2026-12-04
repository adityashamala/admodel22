"""Shared helper utilities."""

from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from utils.config import settings


def format_currency(value: float, currency: str | None = None) -> str:
    cur = currency or settings.currency
    symbol = "$" if cur == "USD" else f"{cur} "
    return f"{symbol}{value:,.2f}"


def format_pct(value: float) -> str:
    return f"{value:.1f}%"


def ensure_datetime(df: pd.DataFrame, col: str = "date") -> pd.DataFrame:
    if col in df.columns:
        df = df.copy()
        df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def month_label(dt: datetime | pd.Timestamp) -> str:
    return pd.Timestamp(dt).strftime("%b %Y")


def synthetic_data_notice() -> None:
    st.caption(
        "Demo mode: all accounts, balances, and transactions are synthetic and for hackathon demonstration only. "
        "NEXBANK AI does not connect to real banks or execute real payments."
    )


def safe_error_message(err: Exception, fallback: str = "Something went wrong.") -> str:
    # Avoid leaking secrets; return generic message plus exception type only.
    return f"{fallback} ({type(err).__name__})"
