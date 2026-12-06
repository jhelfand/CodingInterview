from api.score import Payment, score
from rules.engine import evaluate


def make(**kw):
    base = dict(payment_id="p1", amount=120.0, currency="USD", counterparty="Blue Bottle",
                merchant_category="5814", cross_border=False, txns_last_hour=1)
    base.update(kw)
    return Payment(**base)


def test_clean_payment_triggers_nothing():
    assert evaluate(make()) == []


def test_sanctioned_counterparty():
    assert "R-01" in evaluate(make(counterparty="ACME-SHELL-LTD"))


def test_large_amount():
    assert "R-04" in evaluate(make(amount=15_000))


def test_high_risk_mcc():
    assert "R-09" in evaluate(make(merchant_category="7995"))


def test_cross_border_large():
    assert "R-12" in evaluate(make(cross_border=True, amount=4_000))


def test_velocity():
    assert "R-17" in evaluate(make(txns_last_hour=12))


def test_sanctioned_payment_is_declined():
    assert score(make(counterparty="ACME-SHELL-LTD"))["decision"] == "decline"


def test_clean_payment_is_approved():
    assert score(make())["decision"] == "approve"


def test_sanctions_screened_once_per_payment(monkeypatch):
    # Regression for the 2026-12-11 /score p99 incident: COMP-311 re-screened
    # the counterparty once per rule (5x the paid ~10 ms vendor call).
    from rules import sanctions
    calls = []
    real = sanctions.lookup
    monkeypatch.setattr(sanctions, "lookup", lambda cp: calls.append(cp) or real(cp))
    evaluate(make(counterparty="ACME-SHELL-LTD", amount=15_000))
    assert calls == ["ACME-SHELL-LTD"]
