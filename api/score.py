"""Entry point for the /score endpoint.

A payment comes in, the rules engine evaluates it, the fraud model scores it,
fees are calculated, and a decision is returned.
"""
from dataclasses import dataclass

from models.fees import total_fee
from models.fraud_model import model_score
from rules.engine import evaluate


@dataclass
class Payment:
    payment_id: str
    amount: float
    currency: str
    counterparty: str
    merchant_category: str
    cross_border: bool
    txns_last_hour: int = 0


def score(payment: Payment) -> dict:
    """Score one payment and return the decision payload."""
    triggered = evaluate(payment)
    risk = model_score(payment, triggered)
    decision = "decline" if "R-01" in triggered else ("review" if risk >= 0.7 else "approve")
    return {
        "payment_id": payment.payment_id,
        "decision": decision,
        "risk": round(risk, 3),
        "rules_triggered": triggered,
        "fee": str(total_fee(payment.amount, payment.cross_border)),
    }
