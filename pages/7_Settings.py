"""Settings and diagnostics page."""

from __future__ import annotations

import os

import streamlit as st

from components.layout import init_page
from components.style import page_header
from database.seed_data import seed_database
from database.db import load_transactions
from utils.config import settings
from utils.helpers import synthetic_data_notice


df, account = init_page("Settings", icon="⚙️")
page_header("Settings", "Configuration, demo controls, and deployment information.")

st.markdown("### Demo Account")
st.markdown(
    f"""<div class="nx-card">
    <strong>User:</strong> {account.get('user_name')}<br/>
    <strong>Account:</strong> {account.get('account_name')}<br/>
    <strong>Starting Balance:</strong> ${float(account.get('starting_balance', 0)):,.2f}<br/>
    <strong>Transactions Loaded:</strong> {len(df):,}
    </div>""",
    unsafe_allow_html=True,
)

st.markdown("### NVIDIA NIM Configuration")
api_configured = bool(os.getenv("NVIDIA_API_KEY") or settings.nvidia_api_key)
st.write({
    "NVIDIA_API_KEY configured": api_configured,
    "NVIDIA_BASE_URL": settings.nvidia_base_url,
    "NVIDIA_MODEL": settings.nvidia_model,
    "Request timeout (s)": settings.request_timeout,
})
if not api_configured:
    st.warning("NVIDIA_API_KEY is not configured. The AI assistant will use graceful fallback responses.")
else:
    st.success("NVIDIA_API_KEY detected. The app will not display or log the key.")

st.markdown("### Demo Data Controls")
col1, col2 = st.columns(2)
with col1:
    if st.button("Regenerate Synthetic Demo Data", type="primary"):
        seed_database(force=True)
        st.success("Synthetic demo data regenerated.")
        st.rerun()
with col2:
    st.download_button(
        "Download Sample CSV",
        data=load_transactions().to_csv(index=False).encode("utf-8"),
        file_name="sample_transactions.csv",
        mime="text/csv",
    )

st.markdown("### Deployment (Streamlit Community Cloud)")
st.code(
    """# In Streamlit Community Cloud, add Secrets:
NVIDIA_API_KEY = "your_key_here"
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
NVIDIA_MODEL = "nvidia/nemotron-3.5-bolt-e4b"
""",
    language="toml",
)

st.markdown("### Security & Limitations")
st.markdown(
    """
- Uses **synthetic data only**; no real bank connections.
- Does **not** execute real payments or transfers.
- Anomaly detection is an **educational demonstration**, not real fraud detection.
- API keys are read from environment/secrets and never hardcoded or displayed.
- AI responses are grounded in summarized demo data; always verify important decisions.
"""
)

synthetic_data_notice()
