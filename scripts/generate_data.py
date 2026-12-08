"""Generate the synthetic transactions dataset used in the data science beat.

Rule R-17 (velocity) was tightened on 2026-11-24: threshold lowered from 12 to 8
payments per hour. This raises false positives. All data is synthetic.
Run: python3 scripts/generate_data.py
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(17)
OUT = Path(__file__).resolve().parent.parent / "data" / "transactions.csv"
START, CHANGE, END = date(2026, 11, 10), date(2026, 11, 24), date(2026, 12, 7)
MCCS = ["5411", "5814", "5812", "4829", "6051", "7995", "5999", "4111"]
OTHER_RULES = ["R-04", "R-09", "R-12"]

rows, n = [], 0
d = START
while d <= END:
    for _ in range(1500):
        n += 1
        fraud = random.random() < 0.004
        after = d >= CHANGE
        velocity = random.choices(range(1, 20), weights=[30, 20, 14, 10, 7, 5, 4, 3, 2, 1.5, 1, 1, 1, 0.5, 0.5, 0.5, 0.3, 0.3, 0.2])[0]
        if fraud:
            flagged = random.random() < 0.8
            rule = random.choice(OTHER_RULES + ["R-17"]) if flagged else ""
        else:
            base = random.random() < 0.021
            extra = after and random.random() < 0.013
            flagged = base or extra
            if extra and not base:
                rule = "R-17"
                velocity = random.randint(9, 12)
            elif flagged:
                rule = random.choices(OTHER_RULES + ["R-17"], weights=[3, 3, 3, 2])[0]
            else:
                rule = ""
        rows.append({
            "txn_id": f"T{n:06d}",
            "date": d.isoformat(),
            "amount": round(random.lognormvariate(4.2, 1.1), 2),
            "merchant_category": random.choice(MCCS),
            "cross_border": random.random() < 0.12,
            "txns_last_hour": velocity,
            "flagged": flagged,
            "triggered_rule": rule,
            "confirmed_fraud": fraud,
        })
    d += timedelta(days=1)

with OUT.open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {len(rows):,} rows to {OUT}")
