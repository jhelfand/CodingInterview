"""Generate synthetic analyst feedback from the console's beta week (Dec 7-10, 2026).

Run: python3 scripts/generate_feedback_seed.py
"""
import json
import random
from pathlib import Path

random.seed(7)
OUT = Path(__file__).resolve().parent.parent / "data" / "feedback_seed.jsonl"

CLEAR_COMMENTS = {
    "R-17": ["Regular commuter, high volume is normal", "Payroll batch from known employer",
             "Subscription renewals, same merchant", "Known small-business customer, busy day",
             "Transit taps, not card testing"],
    "R-12": ["Recurring supplier invoice", "Verified with customer by phone"],
    "R-09": ["Licensed operator, customer history clean"],
    "R-04": ["Property deposit, documents on file"],
}
ESCALATE_COMMENTS = {
    "R-17": ["Rapid small charges across new merchants", "Velocity plus new device"],
    "R-12": ["New beneficiary in high-risk corridor", "Amount far above customer norm"],
    "R-09": ["Quasi-cash pattern, possible structuring"],
    "R-04": ["Large wire to newly opened account", "Customer unreachable for verification"],
}
# How often analysts clear each rule's flags (R-17 mostly cleared after the Nov 24 change)
CLEAR_RATE = {"R-17": 0.82, "R-12": 0.45, "R-09": 0.35, "R-04": 0.3}
MIX = ["R-17"] * 26 + ["R-12"] * 10 + ["R-09"] * 8 + ["R-04"] * 8

rows = []
for i, rule in enumerate(MIX):
    action = "clear" if random.random() < CLEAR_RATE[rule] else "escalate"
    model_decision = "approve" if rule == "R-17" and random.random() < 0.8 else random.choice(["review", "approve"])
    day = 7 + i % 4
    rows.append({
        "payment_id": f"PAY-87{100 + i:03d}",
        "action": action,
        "comment": random.choice((CLEAR_COMMENTS if action == "clear" else ESCALATE_COMMENTS)[rule]),
        "model_decision": model_decision,
        "rules": [rule],
        "risk": round(random.uniform(0.1, 0.9), 2),
        "ts": f"2026-12-{day:02d}T{random.randint(9, 17):02d}:{random.randint(0, 59):02d}:00Z",
        "source": "beta",
    })

OUT.write_text("".join(json.dumps(r) + "\n" for r in sorted(rows, key=lambda r: r["ts"])))
print(f"wrote {len(rows)} feedback entries to {OUT}")
