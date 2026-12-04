"""Sidebar navigation and branding."""

from __future__ import annotations

import streamlit as st

from utils.config import settings
from utils.helpers import synthetic_data_notice


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(
            f"""
<div style="padding:0.2rem 0 0.8rem 0;">
  <div style="font-size:1.5rem; font-weight:800; letter-spacing:-0.03em;">
    <span style="color:#2dd4bf;">NEX</span>BANK <span style="color:#9fb0c9;font-weight:600;">AI</span>
  </div>
  <div style="color:#9fb0c9; font-size:0.9rem; margin-top:0.15rem;">Intelligent Banking Copilot</div>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
<div class="nx-card" style="margin-bottom:1rem;">
  <div style="font-size:0.78rem;color:#9fb0c9;text-transform:uppercase;letter-spacing:.05em;">Demo Account</div>
  <div style="font-weight:600;margin-top:0.2rem;">{settings.demo_user}</div>
  <div style="color:#9fb0c9;font-size:0.88rem;">{settings.demo_account}</div>
</div>
""",
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigate",
            [
                "Overview",
                "AI Banking Assistant",
                "Transactions",
                "Spending Insights",
                "Fraud & Anomaly Monitoring",
                "Financial Coach",
                "Settings",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown('<div class="small-muted">HackWithHyderabad 4.0 • MVP Demo</div>', unsafe_allow_html=True)
        synthetic_data_notice()
    return page
