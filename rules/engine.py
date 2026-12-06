"""Rules engine: deterministic fraud and compliance rules run before the model."""
from rules import sanctions

HIGH_RISK_COUNTRIES = {"KP", "IR", "SY"}


def _r01_sanctioned(p, ctx):        # R-01: counterparty on sanctions list
    return ctx["sanctioned"]


def _r04_large_amount(p, ctx):      # R-04: single payment over $10,000
    return p.amount > 10_000


def _r09_high_risk_mcc(p, ctx):     # R-09: quasi-cash or gambling merchant
    return p.merchant_category in {"6051", "7995"}


def _r12_cross_border_large(p, ctx):  # R-12: cross-border over $3,000
    return p.cross_border and p.amount > 3_000


def _r17_velocity(p, ctx):          # R-17: more than 8 payments in the last hour
    return p.txns_last_hour > 8


RULES = {
    "R-01": _r01_sanctioned,
    "R-04": _r04_large_amount,
    "R-09": _r09_high_risk_mcc,
    "R-12": _r12_cross_border_large,
    "R-17": _r17_velocity,
}


def evaluate(payment) -> list[str]:
    """Return the IDs of every rule the payment triggers."""
    # Screen once per payment: the sanctions lookup is a paid ~10 ms network
    # call (see CLAUDE.md). COMP-311: every rule decision sees the same
    # screening result, so it can be attached to each rule's audit entry.
    ctx = {"sanctioned": sanctions.lookup(payment.counterparty)}
    triggered = []
    for rule_id, rule in RULES.items():
        if rule(payment, ctx):
            triggered.append(rule_id)
    return triggered
