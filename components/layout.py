"""Reusable Streamlit page setup."""

from __future__ import annotations

import streamlit as st

from components.style import inject_css
from database.seed_data import seed_database
from database.db import load_transactions, load_account


def init_page(title: str, icon: str = "🏦", layout: str = "wide") -> tuple:
    st.set_page_config(page_title=f"{title} | NEXBANK AI", page_icon=icon, layout=layout)
    inject_css()
    seed_database()
    df = load_transactions()
    account = load_account()
    return df, account
