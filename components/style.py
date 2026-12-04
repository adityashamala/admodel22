"""Shared Streamlit styling for NEXBANK AI."""

from __future__ import annotations

import streamlit as st


def inject_css() -> None:
    st.markdown(
        """
<style>
:root {
  --bg: #0b1220;
  --bg2: #121b2f;
  --card: #162033;
  --card2: #1b2740;
  --text: #e6edf7;
  --muted: #9fb0c9;
  --accent: #2dd4bf;
  --accent2: #22c55e;
  --border: rgba(148,163,184,0.14);
  --danger: #fb7185;
  --warn: #fbbf24;
}
.stApp {
  background: radial-gradient(1200px 600px at 10% -10%, rgba(45,212,191,0.12), transparent 40%),
              radial-gradient(900px 500px at 100% 0%, rgba(34,197,94,0.08), transparent 35%),
              linear-gradient(180deg, #0a111d 0%, #0b1220 100%);
  color: var(--text);
}
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0f1728 0%, #111c30 100%);
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] * { color: var(--text); }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1400px; }
h1, h2, h3 { color: var(--text) !important; letter-spacing: -0.02em; }
p, li, label, span, div { color: var(--text); }
.small-muted { color: var(--muted); font-size: 0.92rem; }
.nx-card {
  background: linear-gradient(180deg, rgba(22,32,51,0.95), rgba(18,27,47,0.95));
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 1rem 1.1rem;
  box-shadow: 0 8px 24px rgba(0,0,0,0.18);
}
.nx-kpi-label { color: var(--muted); font-size: 0.82rem; text-transform: uppercase; letter-spacing: .06em; }
.nx-kpi-value { font-size: 1.7rem; font-weight: 700; color: var(--text); margin: 0.2rem 0; }
.nx-kpi-delta { font-size: 0.85rem; color: var(--muted); }
.nx-badge {
  display: inline-block; padding: 0.2rem 0.55rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600;
  border: 1px solid var(--border); background: rgba(45,212,191,0.1); color: var(--accent);
}
div[data-testid="stMetric"] {
  background: linear-gradient(180deg, rgba(22,32,51,0.95), rgba(18,27,47,0.95));
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 0.9rem 1rem;
}
div[data-testid="stMetric"] label { color: var(--muted) !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: var(--text) !important; }
.stButton > button {
  background: linear-gradient(135deg, #1f9d8d, #22c55e);
  color: #041018; border: 0; border-radius: 10px; font-weight: 600; padding: 0.55rem 1rem;
}
.stButton > button:hover { filter: brightness(1.05); color: #041018; }
.stDownloadButton > button {
  background: rgba(45,212,191,0.12); color: var(--text); border: 1px solid rgba(45,212,191,0.3); border-radius: 10px;
}
div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, div[data-baseweb="base-input"] > div,
textarea, .stDateInput input {
  background-color: rgba(22,32,51,0.8) !important;
  border-color: var(--border) !important;
  color: var(--text) !important;
}
.stDataFrame, div[data-testid="stTable"] { border: 1px solid var(--border); border-radius: 12px; overflow: hidden; }
[data-testid="stChatMessage"] { background: rgba(22,32,51,0.55); border: 1px solid var(--border); border-radius: 14px; }
hr { border-color: var(--border); }
.streamlit-expanderHeader { background: rgba(22,32,51,0.5); border-radius: 10px; }
/* Plotly chart container */
.js-plotly-plot .plotly .main-svg { border-radius: 12px; }
</style>
""",
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, badge: str = "Demo Data") -> None:
    st.markdown(
        f"""
<div style="margin-bottom:1.2rem;">
  <span class="nx-badge">{badge}</span>
  <h1 style="margin:0.35rem 0 0.2rem 0; font-size:2rem;">{title}</h1>
  <div class="small-muted">{subtitle}</div>
</div>
""",
        unsafe_allow_html=True,
    )
