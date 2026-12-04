"""SQLite database layer for NEXBANK AI."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from utils.config import settings


SCHEMA = """
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id TEXT PRIMARY KEY,
    date TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    transaction_type TEXT NOT NULL CHECK(transaction_type IN ('income','expense')),
    merchant TEXT NOT NULL,
    payment_method TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);
CREATE INDEX IF NOT EXISTS idx_transactions_type ON transactions(transaction_type);

CREATE TABLE IF NOT EXISTS account (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    user_name TEXT NOT NULL,
    account_name TEXT NOT NULL,
    starting_balance REAL NOT NULL
);
"""


def get_db_path() -> Path:
    settings.db_path.parent.mkdir(parents=True, exist_ok=True)
    return settings.db_path


@contextmanager
def get_connection():
    conn = sqlite3.connect(get_db_path(), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def has_transactions() -> bool:
    with get_connection() as conn:
        row = conn.execute("SELECT COUNT(*) AS c FROM transactions").fetchone()
        return bool(row and row["c"] > 0)


def seed_account() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO account (id, user_name, account_name, starting_balance)
            VALUES (1, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
                user_name=excluded.user_name,
                account_name=excluded.account_name,
                starting_balance=excluded.starting_balance
            """,
            (settings.demo_user, settings.demo_account, settings.starting_balance),
        )


def replace_transactions(df: pd.DataFrame) -> None:
    required = [
        "transaction_id",
        "date",
        "description",
        "category",
        "amount",
        "transaction_type",
        "merchant",
        "payment_method",
    ]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    clean = df[required].copy()
    clean["date"] = pd.to_datetime(clean["date"], errors="coerce").dt.strftime("%Y-%m-%d")
    clean["amount"] = pd.to_numeric(clean["amount"], errors="coerce")
    clean["transaction_type"] = clean["transaction_type"].str.lower().str.strip()
    clean = clean.dropna(subset=["date", "amount", "transaction_id"])
    clean = clean.drop_duplicates(subset=["transaction_id"])
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions")
        clean.to_sql("transactions", conn, if_exists="append", index=False)


def load_transactions() -> pd.DataFrame:
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM transactions ORDER BY date DESC, transaction_id DESC", conn)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
    return df


def load_account() -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM account WHERE id = 1").fetchone()
    if not row:
        return {
            "user_name": settings.demo_user,
            "account_name": settings.demo_account,
            "starting_balance": settings.starting_balance,
        }
    return dict(row)
