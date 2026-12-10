"""Analyst feedback: the human-in-the-loop signal on the model's decisions.

Each entry is a decision trace: what the model decided, which rules fired, what the
analyst did, and why. Beta-week entries come from data/feedback_seed.jsonl; new ones
are appended to runtime/feedback.jsonl (git-ignored, cleared by reset-demo.sh).
"""
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

from api.sample_queue import QUEUE
from api.score import score

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "data" / "feedback_seed.jsonl"
RUNTIME = ROOT / "runtime" / "feedback.jsonl"
ACTIONS = {"clear", "escalate"}
MAX_COMMENT = 500


class FeedbackError(ValueError):
    pass


def _read(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def all_feedback() -> list[dict]:
    return _read(SEED) + _read(RUNTIME)


def record(body: dict) -> dict:
    """Validate an analyst's decision and append it as a decision trace."""
    payment_id = str(body.get("payment_id", ""))
    action = body.get("action")
    comment = str(body.get("comment", "")).strip()
    if action not in ACTIONS:
        raise FeedbackError("action must be 'clear' or 'escalate'")
    if not comment:
        raise FeedbackError("a comment is required")
    if len(comment) > MAX_COMMENT:
        raise FeedbackError(f"comment must be {MAX_COMMENT} characters or fewer")
    payment = next((p for p in QUEUE if p.payment_id == payment_id), None)
    if payment is None:
        raise FeedbackError(f"unknown payment {payment_id!r}")

    # Look the model's view up server-side rather than trusting the browser.
    result = score(payment)
    entry = {
        "payment_id": payment_id,
        "action": action,
        "comment": comment,
        "model_decision": result["decision"],
        "rules": result["rules_triggered"],
        "risk": result["risk"],
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "live",
    }
    RUNTIME.parent.mkdir(exist_ok=True)
    with RUNTIME.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def agrees(entry: dict) -> bool:
    """The analyst agreed with the model if they cleared an approve or escalated a review/decline."""
    if entry["action"] == "clear":
        return entry["model_decision"] == "approve"
    return entry["model_decision"] in ("review", "decline")


def summary() -> dict:
    entries = all_feedback()
    by_rule: dict[str, dict[str, int]] = defaultdict(lambda: {"clear": 0, "escalate": 0})
    for e in entries:
        for rule in e["rules"]:
            by_rule[rule][e["action"]] += 1
    rules = [
        {"rule_id": r, "cleared": c["clear"], "escalated": c["escalate"],
         "clear_rate": round(c["clear"] / (c["clear"] + c["escalate"]) * 100)}
        for r, c in sorted(by_rule.items())
    ]
    return {
        "total": len(entries),
        "live": sum(1 for e in entries if e["source"] == "live"),
        "agreement_pct": round(sum(agrees(e) for e in entries) / len(entries) * 100) if entries else 0,
        "rules": rules,
        # Live entries first (newest first), then beta-week entries.
        "recent": sorted(entries, key=lambda e: (e["source"] == "live", e["ts"]), reverse=True)[:5],
    }
