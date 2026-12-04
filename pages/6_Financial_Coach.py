"""Financial Coach page."""

from __future__ import annotations

import streamlit as st

from components.layout import init_page
from components.style import page_header
from services.llm_service import LLMService
from services.analytics_service import summarize_for_llm, get_kpis, get_spending_insights
from utils.helpers import format_currency, synthetic_data_notice


df, account = init_page("Financial Coach", icon="🎯")
page_header(
    "AI Financial Coach",
    "Personalized, educational budgeting guidance based on your synthetic demo data.",
    badge="AI Coach",
)

kpis = get_kpis(df, account.get("starting_balance", 0.0))
ins = get_spending_insights(df)

c1, c2, c3 = st.columns(3)
c1.metric("Monthly Income", format_currency(kpis["monthly_income"]))
c2.metric("Monthly Expenses", format_currency(kpis["monthly_expenses"]))
c3.metric("Monthly Savings", format_currency(kpis["monthly_savings"]))

# Grounded quick budget suggestion (calculated, not LLM)
st.markdown("### Quick Budget Snapshot (Calculated)")
income = kpis["monthly_income"]
if income > 0:
    needs = income * 0.50
    wants = income * 0.30
    savings = income * 0.20
    b1, b2, b3 = st.columns(3)
    b1.markdown(f'<div class="nx-card"><div class="nx-kpi-label">Needs (50%)</div><div class="nx-kpi-value">{format_currency(needs)}</div><div class="small-muted">Housing, bills, groceries, essentials</div></div>', unsafe_allow_html=True)
    b2.markdown(f'<div class="nx-card"><div class="nx-kpi-label">Wants (30%)</div><div class="nx-kpi-value">{format_currency(wants)}</div><div class="small-muted">Dining, entertainment, shopping</div></div>', unsafe_allow_html=True)
    b3.markdown(f'<div class="nx-card"><div class="nx-kpi-label">Savings (20%)</div><div class="nx-kpi-value">{format_currency(savings)}</div><div class="small-muted">Emergency fund, goals, investments</div></div>', unsafe_allow_html=True)
    st.caption("This 50/30/20 split is a general educational guideline, not personalized financial advice.")
else:
    st.info("Not enough income data in the current month to calculate a budget snapshot.")

st.markdown("### AI Coaching Summary")
st.caption("Generated from your synthetic data context. Educational only; no guaranteed returns or coercive advice.")

if st.button("Generate Personalized Coaching", type="primary"):
    with st.spinner("Generating coaching insights..."):
        llm = LLMService()
        context = summarize_for_llm(df, account.get("starting_balance", 0.0))
        coaching = llm.generate_coaching(context)
        st.session_state["coaching_text"] = coaching

if st.session_state.get("coaching_text"):
    st.markdown(f'<div class="nx-card">{st.session_state["coaching_text"]}</div>', unsafe_allow_html=True)

if ins["savings_opportunities"]:
    st.markdown("### Data-Driven Opportunities")
    for op in ins["savings_opportunities"]:
        st.markdown(
            f"- **{op['category']}**: {format_currency(op['amount'])} ({op['share_pct']:.1f}% of expenses). {op['suggestion']}"
        )

synthetic_data_notice()
