"""Anomaly detection demonstration using Isolation Forest."""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

from services.analytics_service import normalize_transactions


def detect_anomalies(df: pd.DataFrame, contamination: float = 0.04) -> pd.DataFrame:
    df = normalize_transactions(df)
    expenses = df[df["transaction_type"] == "expense"].copy()
    if expenses.empty:
        return pd.DataFrame()

    # Feature engineering
    expenses["day_of_week"] = expenses["date"].dt.dayofweek
    expenses["day_of_month"] = expenses["date"].dt.day
    expenses["hour"] = expenses["date"].dt.hour.fillna(12)
    expenses["amount_log"] = np.log1p(expenses["amount"])

    cat_avg = expenses.groupby("category")["amount"].transform("mean")
    cat_std = expenses.groupby("category")["amount"].transform("std").replace(0, 1).fillna(1)
    expenses["cat_zscore"] = (expenses["amount"] - cat_avg) / cat_std
    expenses["cat_avg"] = cat_avg

    global_mean = expenses["amount"].mean()
    global_std = expenses["amount"].std() or 1.0
    expenses["global_zscore"] = (expenses["amount"] - global_mean) / global_std

    cat_dummies = pd.get_dummies(expenses["category"], prefix="cat")
    features = pd.concat([
        expenses[["amount_log", "day_of_week", "day_of_month", "hour", "cat_zscore", "global_zscore"]],
        cat_dummies,
    ], axis=1).fillna(0.0)

    model = IsolationForest(
        n_estimators=200,
        contamination=min(max(contamination, 0.01), 0.15),
        random_state=42,
    )
    preds = model.fit_predict(features.values)
    scores = model.decision_function(features.values)  # lower = more anomalous

    expenses["anomaly_flag"] = preds == -1
    expenses["anomaly_score"] = scores
    flagged = expenses[expenses["anomaly_flag"]].copy()
    if flagged.empty:
        return flagged

    # Risk indicator based on score percentile among flagged
    score_min, score_max = flagged["anomaly_score"].min(), flagged["anomaly_score"].max()
    rng = (score_max - score_min) or 1.0

    def risk(score: float) -> str:
        norm = (score - score_min) / rng  # 0 most anomalous, 1 least
        if norm <= 0.33:
            return "High"
        if norm <= 0.66:
            return "Medium"
        return "Low"

    flagged["risk"] = flagged["anomaly_score"].apply(risk)
    flagged["reason"] = flagged.apply(_reason, axis=1)
    flagged = flagged.sort_values(["anomaly_score", "amount"], ascending=[True, False])
    return flagged[[
        "transaction_id", "date", "description", "category", "amount",
        "transaction_type", "merchant", "payment_method", "anomaly_score", "risk", "reason"
    ]]


def _reason(row: pd.Series) -> str:
    reasons = []
    amt = float(row.get("amount", 0))
    cat_avg = float(row.get("cat_avg", 0))
    cat_z = float(row.get("cat_zscore", 0))
    g_z = float(row.get("global_zscore", 0))
    if cat_avg > 0 and amt > cat_avg * 2:
        reasons.append(f"Amount is {amt / cat_avg:.1f}x higher than typical {row.get('category', 'category')} spend")
    if g_z >= 2.5:
        reasons.append("Amount is far above overall spending average")
    if cat_z >= 2:
        reasons.append("Unusual for this category compared to your history")
    hour = row.get("hour")
    if pd.notna(hour) and (int(hour) <= 5 or int(hour) >= 23):
        reasons.append("Occurred at an unusual hour")
    if not reasons:
        reasons.append("Pattern differs from your historical transaction behavior")
    return "; ".join(reasons[:2]) + "."
