"""Synthetic data generation and seeding."""

from __future__ import annotations

from datetime import datetime, timedelta
import random

import numpy as np
import pandas as pd

from database.db import init_db, has_transactions, replace_transactions, seed_account
from utils.config import settings


CATEGORIES = {
    "Food": ["Whole Foods Market", "Starbucks", "Chipotle", "Local Bistro", "Uber Eats"],
    "Shopping": ["Amazon", "Target", "Nike Store", "Apple Store", "IKEA"],
    "Transport": ["Uber", "Lyft", "Shell Gas", "Metro Transit", "Parking Garage"],
    "Entertainment": ["Netflix", "Spotify", "AMC Theatres", "Steam", "Concert Hall"],
    "Bills": ["City Utilities", "Verizon", "Comcast", "Rent Payment", "Water Board"],
    "Healthcare": ["CVS Pharmacy", "City Clinic", "Dental Care", "Vision Center", "Health Insurance"],
    "Education": ["Coursera", "Udemy", "Bookstore", "University Fees", "LinkedIn Learning"],
    "Salary": ["Acme Corp Payroll", "Acme Corp Bonus"],
    "Transfers": ["Savings Transfer", "Friend Transfer", "Investment Transfer"],
    "Other": ["ATM Withdrawal", "Misc Service", "Gift Shop"],
}

PAYMENT_METHODS = ["Debit Card", "Credit Card", "Bank Transfer", "UPI/ACH", "Cash"]


def _rand_date(start: datetime, end: datetime, rng: random.Random) -> datetime:
    delta = end - start
    return start + timedelta(days=rng.randint(0, delta.days), hours=rng.randint(8, 21), minutes=rng.randint(0, 59))


def generate_synthetic_transactions(n: int = 220, seed: int = 42) -> pd.DataFrame:
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    end = datetime.now().replace(hour=12, minute=0, second=0, microsecond=0)
    start = end - timedelta(days=180)

    rows = []
    # Monthly salary
    for i in range(6):
        month_date = (end.replace(day=1) - timedelta(days=30 * i)).replace(day=1)
        salary_date = month_date + timedelta(days=rng.randint(0, 2))
        if salary_date < start or salary_date > end:
            continue
        rows.append({
            "transaction_id": f"TXN-SAL-{i+1:03d}",
            "date": salary_date.strftime("%Y-%m-%d"),
            "description": "Monthly salary deposit",
            "category": "Salary",
            "amount": round(rng.uniform(4800, 5400), 2),
            "transaction_type": "income",
            "merchant": "Acme Corp Payroll",
            "payment_method": "Bank Transfer",
        })

    expense_categories = [c for c in CATEGORIES.keys() if c != "Salary"]
    weights = {
        "Food": 0.20, "Shopping": 0.14, "Transport": 0.12, "Entertainment": 0.10,
        "Bills": 0.14, "Healthcare": 0.07, "Education": 0.05, "Transfers": 0.08, "Other": 0.10,
    }
    cats = list(weights.keys())
    probs = np.array([weights[c] for c in cats], dtype=float)
    probs = probs / probs.sum()

    amount_ranges = {
        "Food": (8, 75), "Shopping": (15, 220), "Transport": (5, 60), "Entertainment": (10, 90),
        "Bills": (40, 350), "Healthcare": (20, 250), "Education": (15, 180), "Transfers": (50, 500), "Other": (10, 120),
    }

    for i in range(n - len(rows)):
        cat = str(np_rng.choice(cats, p=probs))
        lo, hi = amount_ranges[cat]
        amount = float(np_rng.uniform(lo, hi))
        # make bills a bit more recurring/stable
        if cat == "Bills" and rng.random() < 0.5:
            amount = float(rng.choice([79.99, 120.0, 145.5, 210.0, 299.0]))
        dt = _rand_date(start, end, rng)
        merchant = rng.choice(CATEGORIES[cat])
        desc = f"{merchant} - {cat.lower()} purchase" if cat not in ("Bills", "Transfers") else f"{merchant} payment"
        rows.append({
            "transaction_id": f"TXN-{i+1:04d}",
            "date": dt.strftime("%Y-%m-%d"),
            "description": desc,
            "category": cat,
            "amount": round(amount, 2),
            "transaction_type": "expense",
            "merchant": merchant,
            "payment_method": rng.choice(PAYMENT_METHODS),
        })

    # Intentional unusual transactions for anomaly demo
    unusual = [
        {
            "transaction_id": "TXN-ANOM-001",
            "date": (end - timedelta(days=12)).strftime("%Y-%m-%d"),
            "description": "Unusual high-value electronics purchase",
            "category": "Shopping",
            "amount": 2499.99,
            "transaction_type": "expense",
            "merchant": "Apple Store",
            "payment_method": "Credit Card",
        },
        {
            "transaction_id": "TXN-ANOM-002",
            "date": (end - timedelta(days=5)).strftime("%Y-%m-%d"),
            "description": "Unusual late-night transfer",
            "category": "Transfers",
            "amount": 1800.00,
            "transaction_type": "expense",
            "merchant": "Unknown Transfer Recipient",
            "payment_method": "Bank Transfer",
        },
        {
            "transaction_id": "TXN-ANOM-003",
            "date": (end - timedelta(days=28)).strftime("%Y-%m-%d"),
            "description": "Unusually large healthcare charge",
            "category": "Healthcare",
            "amount": 1350.00,
            "transaction_type": "expense",
            "merchant": "City Clinic",
            "payment_method": "Debit Card",
        },
    ]
    rows.extend(unusual)

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["date", "transaction_id"]).reset_index(drop=True)
    # Ensure at least 200
    if len(df) < 200:
        extra = generate_synthetic_transactions(n=200 - len(df), seed=seed + 1)
        df = pd.concat([df, extra], ignore_index=True).drop_duplicates("transaction_id")
    return df


def seed_database(force: bool = False) -> pd.DataFrame:
    init_db()
    seed_account()
    if force or not has_transactions():
        df = generate_synthetic_transactions()
        replace_transactions(df)
        # also write sample csv
        out = settings.db_path.parent.parent / "data" / "sample_transactions.csv"
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(out, index=False)
        return df
    from database.db import load_transactions

    return load_transactions()
