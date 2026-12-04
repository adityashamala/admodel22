"""AI Banking Assistant page."""

from __future__ import annotations

from components.layout import init_page
from components.style import page_header
from components.chat_interface import render_chat
from utils.helpers import synthetic_data_notice


df, account = init_page("AI Banking Assistant", icon="🤖")
page_header(
    "AI Banking Assistant",
    "Ask questions about your demo finances. Answers are grounded in synthetic transaction data and general banking knowledge.",
    badge="AI Copilot",
)

render_chat(df, account.get("starting_balance", 0.0))
synthetic_data_notice()
