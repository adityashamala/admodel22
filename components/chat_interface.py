"""Chat interface component for AI Banking Assistant."""

from __future__ import annotations

import streamlit as st

from services.llm_service import LLMService
from services.analytics_service import summarize_for_llm


SUGGESTED_QUESTIONS = [
    "Why did my spending increase this month?",
    "How much did I spend on food?",
    "Summarise my transactions.",
    "How can I reduce unnecessary expenses?",
    "Explain compound interest.",
]


def render_chat(df, starting_balance: float) -> None:
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = [
            {
                "role": "assistant",
                "content": (
                    "Hi! I'm **NEXBANK AI**, your banking copilot. I can answer questions about your demo transactions, "
                    "spending patterns, and general banking concepts. How can I help?"
                ),
            }
        ]

    llm = LLMService()

    # Suggested questions
    st.markdown('<div class="small-muted" style="margin-bottom:0.4rem;">Try a question:</div>', unsafe_allow_html=True)
    cols = st.columns(len(SUGGESTED_QUESTIONS))
    for i, q in enumerate(SUGGESTED_QUESTIONS):
        if cols[i].button(q, key=f"suggest_{i}", use_container_width=True):
            st.session_state.pending_chat = q

    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Ask about your finances or banking concepts...")
    if st.session_state.get("pending_chat"):
        prompt = st.session_state.pop("pending_chat")

    if prompt:
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing your demo data..."):
                try:
                    context = summarize_for_llm(df, starting_balance)
                    history = st.session_state.chat_messages[:-1]
                    answer = llm.answer_question(prompt, context, history=history)
                except Exception:
                    # Last-resort local fallback so the chat never breaks
                    from services.analytics_service import get_kpis, get_category_spending
                    kpis = get_kpis(df, starting_balance)
                    cats = get_category_spending(df)
                    top = cats.iloc[0]["category"] if not cats.empty else "N/A"
                    answer = (
                        "I hit an internal error while generating a response, but your demo data is available. "
                        f"Monthly expenses: ${kpis['monthly_expenses']:,.2f}, monthly income: ${kpis['monthly_income']:,.2f}, "
                        f"top category: {top}."
                    )
                st.markdown(answer)
        st.session_state.chat_messages.append({"role": "assistant", "content": answer})
