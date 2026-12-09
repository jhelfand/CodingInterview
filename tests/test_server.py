from api.server import ROUTES, review_queue


def test_queue_is_sorted_by_risk():
    risks = [r["risk"] for r in review_queue()]
    assert risks == sorted(risks, reverse=True)


def test_sanctioned_payment_is_declined_in_queue():
    row = next(r for r in review_queue() if r["counterparty"] == "ACME-SHELL-LTD")
    assert row["decision"] == "decline"


def test_health_route():
    assert ROUTES["/api/health"]() == {"status": "ok"}
