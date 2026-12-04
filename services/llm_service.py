"""NVIDIA NIM LLM integration for NEXBANK AI."""

from __future__ import annotations

import json
import re
from typing import Any

import requests

from utils.config import settings


class LLMServiceError(Exception):
    pass


class LLMService:
    def __init__(self) -> None:
        self.api_key = settings.nvidia_api_key
        self.base_url = settings.nvidia_base_url.rstrip("/")
        self.model = settings.nvidia_model
        self.timeout = settings.request_timeout

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.2, max_tokens: int = 700, data_context: dict[str, Any] | None = None, question: str = "") -> str:
        if not self.configured:
            return self._fallback("The NVIDIA NIM API key is not configured. Add NVIDIA_API_KEY to your environment or Streamlit Secrets.", data_context, question)

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "top_p": 0.9,
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=self.timeout)
        except requests.Timeout:
            return self._fallback("The AI service timed out. Please try again in a moment.", data_context, question)
        except requests.RequestException:
            return self._fallback("The AI service is currently unreachable. Please check your connection and try again.", data_context, question)

        if resp.status_code == 401:
            return self._fallback("The AI service rejected the request due to authentication. Please verify the NVIDIA API key configuration.", data_context, question)
        if resp.status_code == 429:
            return self._fallback("The AI service is rate-limited right now. Please wait a few seconds and try again.", data_context, question)
        if resp.status_code >= 400:
            return self._fallback(f"The AI service returned an error (HTTP {resp.status_code}). Please try again shortly.", data_context, question)

        try:
            data = resp.json()
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                # Some providers return structured content parts
                parts = []
                for p in content:
                    if isinstance(p, dict) and p.get("type") == "text":
                        parts.append(str(p.get("text", "")))
                content = "\n".join([p for p in parts if p]).strip()
            if not isinstance(content, str) or not content.strip():
                raise ValueError("empty content")
            return content.strip()
        except Exception:
            return self._fallback("The AI service returned an unexpected response. Please try again.", data_context, question)

    @staticmethod
    def _fmt_money(v: Any) -> str:
        try:
            return f"${float(v):,.2f}"
        except Exception:
            return "$0.00"

    @classmethod
    def _local_answer(cls, question: str, data_context: dict[str, Any]) -> str:
        q = (question or "").lower()
        kpis = data_context.get("kpis", {}) if isinstance(data_context, dict) else {}
        top_categories = data_context.get("top_categories", []) or []
        monthly = data_context.get("monthly", []) or []
        month_comparison = data_context.get("month_comparison") or {}
        unusual = data_context.get("unusual_increases", []) or []
        recent = data_context.get("recent_transactions", []) or []

        if any(w in q for w in ["how much", "spent", "spend"]) and "food" in q:
            food = next((c for c in top_categories if str(c.get("category", "")).lower() == "food"), None)
            if food:
                return f"Based on your demo data, total Food spending is **{cls._fmt_money(food.get('amount', 0))}**."
        if "why" in q and "increase" in q and "spending" in q:
            if month_comparison:
                change = cls._fmt_money(month_comparison.get("expense_change", 0))
                pct = float(month_comparison.get("expense_change_pct", 0) or 0)
                msg = (
                    f"Based on demo data, expenses changed by **{change} ({pct:+.1f}%)** from "
                    f"{month_comparison.get('previous_month', 'last month')} to {month_comparison.get('current_month', 'this month')}."
                )
                if unusual:
                    top = unusual[0]
                    msg += (
                        f" The largest unusual increase was in **{top.get('category')}** "
                        f"(+{cls._fmt_money(top.get('increase_amount', 0))}, +{float(top.get('increase_pct', 0)):.1f}%)."
                    )
                return msg
        if "summar" in q and ("transaction" in q or "spending" in q or "finance" in q):
            lines = [
                f"- Monthly income: **{cls._fmt_money(kpis.get('monthly_income', 0))}**",
                f"- Monthly expenses: **{cls._fmt_money(kpis.get('monthly_expenses', 0))}**",
                f"- Monthly savings: **{cls._fmt_money(kpis.get('monthly_savings', 0))}**",
                f"- Demo balance: **{cls._fmt_money(kpis.get('total_balance', 0))}**",
            ]
            if top_categories:
                top = ", ".join([f"{c.get('category')}: {cls._fmt_money(c.get('amount', 0))}" for c in top_categories[:3]])
                lines.append(f"- Top categories: {top}")
            return "Here's a quick summary from your demo data:\n" + "\n".join(lines)
        if "top" in q and "categor" in q:
            if top_categories:
                top = "\n".join([f"- {c.get('category')}: {cls._fmt_money(c.get('amount', 0))}" for c in top_categories[:5]])
                return "Top spending categories (demo data):\n" + top
        if "recent" in q and "transaction" in q:
            if recent:
                rows = "\n".join([
                    f"- {r.get('date')}: {r.get('description')} ({r.get('category')}) {cls._fmt_money(r.get('amount', 0))}"
                    for r in recent[:5]
                ])
                return "Most recent demo transactions:\n" + rows
        if "monthly" in q and ("trend" in q or "income" in q or "expense" in q):
            if monthly:
                rows = "\n".join([
                    f"- {m.get('month')}: income {cls._fmt_money(m.get('income', 0))}, expenses {cls._fmt_money(m.get('expenses', 0))}, net {cls._fmt_money(m.get('net', 0))}"
                    for m in monthly[-6:]
                ])
                return "Monthly trend (demo data):\n" + rows
        if "balance" in q:
            return f"Your current demo balance is **{cls._fmt_money(kpis.get('total_balance', 0))}** (synthetic data)."
        return ""

    @staticmethod
    def _fallback(reason: str, data_context: dict[str, Any] | None = None, question: str = "") -> str:
        base = (
            f"{reason}\n\n"
            "I can still help with calculated insights from your demo data: ask about spending totals, "
            "top categories, monthly trends, or transaction summaries."
        )
        if not data_context:
            return base
        local = LLMService._local_answer(question, data_context)
        # generic summary if no question-specific local answer
        if not local:
            kpis = data_context.get("kpis", {})
            local = (
                f"Monthly income: {LLMService._fmt_money(kpis.get('monthly_income', 0))}; "
                f"Monthly expenses: {LLMService._fmt_money(kpis.get('monthly_expenses', 0))}; "
                f"Demo balance: {LLMService._fmt_money(kpis.get('total_balance', 0))}."
            )
        label = "Direct answer from demo data" if question else "Calculated from demo data"
        return f"{base}\n\n**{label}:**\n{local}"

    def build_system_prompt(self, data_context: dict[str, Any]) -> str:
        context_json = json.dumps(data_context, default=str)
        return (
            "You are NEXBANK AI, a helpful, trustworthy banking copilot for a hackathon demo app. "
            "You assist with understanding synthetic personal finance data, budgeting, and banking concepts.\n\n"
            "RULES:\n"
            "- Use ONLY the provided DATA CONTEXT for any user-specific numbers, transactions, balances, trends, or insights.\n"
            "- Never fabricate balances, transactions, merchants, dates, or financial history.\n"
            "- If the answer is not supported by the data context, say so clearly.\n"
            "- Clearly distinguish calculated facts from general educational explanations.\n"
            "- Never request or ask users to share passwords, OTPs, PINs, CVV, or full card numbers.\n"
            "- Never claim to execute transfers, payments, card blocks, or real banking actions.\n"
            "- Do not provide guaranteed investment returns or unsupported financial claims.\n"
            "- Keep responses concise, clear, and professional.\n"
            "- When reporting numbers, include currency ($) and be precise.\n"
            "- This is synthetic demo data; do not imply real bank access.\n\n"
            f"DATA CONTEXT (synthetic):\n{context_json}"
        )

    def answer_question(self, question: str, data_context: dict[str, Any], history: list[dict[str, str]] | None = None) -> str:
        # For data-specific questions, we can provide a reliable local answer if the LLM fails.
        messages = [{"role": "system", "content": self.build_system_prompt(data_context)}]
        for msg in (history or [])[-8:]:
            if msg.get("role") in {"user", "assistant"} and msg.get("content"):
                messages.append({"role": msg["role"], "content": str(msg["content"])})
        messages.append({"role": "user", "content": question})
        return self.chat(messages, data_context=data_context, question=question)

    def generate_coaching(self, data_context: dict[str, Any]) -> str:
        prompt = (
            "Create a personalized financial coaching summary based on the DATA CONTEXT. "
            "Include: 1) spending habits summary, 2) 3 practical budgeting improvements, "
            "3) a simple monthly budget suggestion with dollar amounts grounded in the data, "
            "4) one short financial literacy tip. Be educational and non-coercive."
        )
        return self.answer_question(prompt, data_context)
