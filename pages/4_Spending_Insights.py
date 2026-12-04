"""Spending insights page."""

from __future__ import annotations

import streamlit as st

from components.layout import init_page
from components.style import page_header
from components.charts import daily_spend_chart, category_donut
from services.analytics_service import get_spending_insights, get_category_spending
from utils.helpers import format_currency, synthetic_data_notice


df, _account = init_page("Spending Insights", icon="📊")
page_header("Spending Insights", "Calculated insights from your synthetic transaction history. No LLM arithmetic.")

ins = get_spending_insights(df)
cat = get_category_spending(df)

c1, c2, c3 = st.columns(3)
c1.metric("Highest Spending Category", ins["top_category"] or "N/A")
c2.metric("Top Category Spend", format_currency(ins["top_category_amount"]))
c3.metric("Average Daily Spend", format_currency(ins["avg_daily_spend"]))

left, right = st.columns([1.4, 1])
with left:
    st.plotly_chart(daily_spend_chart(df), use_container_width=True)
with right:
    st.plotly_chart(category_donut(cat.head(8)), use_container_width=True)

if ins["month_comparison"]:
    mc = ins["month_comparison"]
    st.markdown("### Month-over-Month Comparison")
    a, b, c = st.columns(3)
    prev_expenses = 0.0
    if len(ins["monthly_trend"]) >= 2:
        prev_expenses = float(ins["monthly_trend"].iloc[-2]["expenses"])
    current_expenses = prev_expenses + float(mc["expense_change"])
    a.metric(
        f"Expenses ({mc['current_month']})",
        format_currency(current_expenses),
        delta=f"{mc['expense_change_pct']:+.1f}% vs {mc['previous_month']}",
        delta_color="inverse",
    )
    b.metric("Expense Change", format_currency(mc["expense_change"]), delta=f"{mc['expense_change_pct']:+.1f}%", delta_color="inverse")
    c.metric("Income Change", format_currency(mc["income_change"]))

st.markdown("### Unusual Spending Increases")
if ins["unusual_increases"]:
    for item in ins["unusual_increases"]:
        st.markdown(
            f"""<div class="nx-card" style="margin-bottom:0.6rem;">
            <strong>{item['category']}</strong>: {format_currency(item['previous_amount'])} ({item['previous_month']}) → {format_currency(item['current_amount'])} ({item['current_month']})
            <span style="color:#fb7185;font-weight:600;"> (+{item['increase_pct']:.1f}%, +{format_currency(item['increase_amount'])})</span>
            </div>""",
            unsafe_allow_html=True,
        )
else:
    st.info("No significant unusual category increases detected in the latest month comparison.")

st.markdown("### Recurring Expenses")
rec = ins["recurring_expenses"]
if rec is not None and not rec.empty:
    show = rec.copy()
    show["avg_amount"] = show["avg_amount"].map(lambda x: format_currency(float(x)))
    show["last_date"] = show["last_date"].dt.strftime("%Y-%m-%d")
    st.dataframe(show[["merchant", "category", "months", "count", "avg_amount", "last_date"]], use_container_width=True, hide_index=True)
else:
    st.info("No recurring expense patterns detected yet.")

st.markdown("### Potential Savings Opportunities")
if ins["savings_opportunities"]:
    for op in ins["savings_opportunities"]:
        st.markdown(
            f"""<div class="nx-card" style="margin-bottom:0.6rem;">
            <strong>{op['category']}</strong> — {format_currency(op['amount'])} ({op['share_pct']:.1f}% of expenses)<br/>
            <span class="small-muted">{op['suggestion']}</span></div>""",
            unsafe_allow_html=True,
        )
else:
    st.success("No major discretionary spending hotspots detected. Keep up the good habits.")

synthetic_data_notice()
