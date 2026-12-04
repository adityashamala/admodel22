"""Anomaly monitoring page - educational demonstration."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from components.layout import init_page
from components.style import page_header
from components.charts import anomaly_scatter
from services.anomaly_service import detect_anomalies
from utils.helpers import format_currency, synthetic_data_notice


df, _account = init_page("Fraud & Anomaly Monitoring", icon="🛡️")
page_header(
    "Fraud & Anomaly Monitoring",
    "Educational anomaly detection demonstration using Isolation Forest on synthetic data. Flagged items are unusual patterns, not confirmed fraud.",
    badge="Demo / Educational",
)

st.warning(
    "This is an educational anomaly detection demonstration, not a real fraud detection system. "
    "A flagged transaction indicates an unusual pattern relative to synthetic history; it does **not** mean the transaction is fraudulent."
)

sensitivity = st.slider("Detection sensitivity (contamination)", min_value=0.01, max_value=0.10, value=0.04, step=0.01)
flagged = detect_anomalies(df, contamination=sensitivity)

# Merge flag into all expenses for chart
plot_df = df[df["transaction_type"] == "expense"].copy()
if not plot_df.empty:
    plot_df["anomaly_flag"] = plot_df["transaction_id"].isin(set(flagged["transaction_id"])) if not flagged.empty else False
st.plotly_chart(anomaly_scatter(plot_df), use_container_width=True)

c1, c2, c3 = st.columns(3)
c1.metric("Transactions Scanned", f"{len(df[df['transaction_type'] == 'expense']):,}")
c2.metric("Flagged Anomalies", f"{len(flagged):,}")
c3.metric("High-Risk Flags", f"{len(flagged[flagged['risk'] == 'High']) if not flagged.empty else 0:,}")

st.markdown("### Flagged Transactions")
if flagged.empty:
    st.success("No anomalies flagged at the current sensitivity level.")
else:
    show = flagged.copy()
    show["date"] = show["date"].dt.strftime("%Y-%m-%d")
    show["amount_display"] = show["amount"].map(format_currency)
    show["anomaly_score"] = show["anomaly_score"].map(lambda x: f"{x:.4f}")
    st.dataframe(
        show[["date", "transaction_id", "merchant", "category", "amount_display", "risk", "reason"]]
        .rename(columns={"amount_display": "amount"}),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("### Details")
    for _, row in flagged.iterrows():
        risk = row["risk"]
        color = "#fb7185" if risk == "High" else "#fbbf24" if risk == "Medium" else "#2dd4bf"
        st.markdown(
            f"""<div class="nx-card" style="margin-bottom:0.6rem; border-left: 4px solid {color};">
            <div style="display:flex; justify-content:space-between; gap:1rem; align-items:center;">
              <div><strong>{row['merchant']}</strong> — {row['description']}<br/>
              <span class="small-muted">{pd.Timestamp(row['date']).strftime('%Y-%m-%d')} • {row['category']} • {row['payment_method']}</span></div>
              <div style="text-align:right;"><div style="font-size:1.1rem;font-weight:700;">{format_currency(row['amount'])}</div>
              <span style="color:{color};font-weight:600;">{risk} Risk</span></div>
            </div>
            <div style="margin-top:0.5rem;color:#cbd5e1;font-size:0.9rem;"><strong>Why flagged:</strong> {row['reason']}</div>
            </div>""",
            unsafe_allow_html=True,
        )

synthetic_data_notice()
