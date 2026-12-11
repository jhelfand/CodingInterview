"""False positives per rule, before and after a rule change.

A false positive is a legitimate payment (confirmed_fraud = False) that a rule flagged.
Rates are per 1,000 legitimate payments so periods of different size compare fairly.
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data" / "transactions.csv"
CHANGE_DATE = "2026-11-24"   # R-17 velocity threshold lowered from 12 to 8
RULES = ["R-04", "R-09", "R-12", "R-17"]


def rule_impact(path: Path = DATA) -> dict:
    df = pd.read_csv(path)
    legit = df[~df["confirmed_fraud"]]
    before = legit[legit["date"] < CHANGE_DATE]
    after = legit[legit["date"] >= CHANGE_DATE]

    def per_1k(frame: pd.DataFrame, rule: str) -> float:
        hits = ((frame["triggered_rule"] == rule) & frame["flagged"]).sum()
        return round(hits / len(frame) * 1000, 1)

    return {
        "change": {"rule_id": "R-17", "date": CHANGE_DATE},
        "overall": {
            "fp_rate_before": round(before["flagged"].mean() * 100, 2),
            "fp_rate_after": round(after["flagged"].mean() * 100, 2),
        },
        "rules": [
            {"rule_id": r, "fp_per_1k_before": per_1k(before, r), "fp_per_1k_after": per_1k(after, r)}
            for r in RULES
        ],
    }
