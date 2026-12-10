import pytest

from api import feedback


@pytest.fixture(autouse=True)
def temp_runtime(tmp_path, monkeypatch):
    monkeypatch.setattr(feedback, "RUNTIME", tmp_path / "feedback.jsonl")


def test_record_requires_a_comment():
    with pytest.raises(feedback.FeedbackError):
        feedback.record({"payment_id": "PAY-88230", "action": "clear", "comment": "  "})


def test_record_rejects_unknown_action():
    with pytest.raises(feedback.FeedbackError):
        feedback.record({"payment_id": "PAY-88230", "action": "approve", "comment": "ok"})


def test_record_uses_server_side_model_view():
    entry = feedback.record({"payment_id": "PAY-88230", "action": "clear",
                             "comment": "Regular customer", "model_decision": "decline"})
    assert entry["model_decision"] == "approve"   # browser's claim is ignored
    assert entry["rules"] == ["R-17"]


def test_summary_counts_live_feedback():
    before = feedback.summary()
    feedback.record({"payment_id": "PAY-88230", "action": "clear", "comment": "Known customer"})
    after = feedback.summary()
    assert after["total"] == before["total"] + 1
    assert after["live"] == before["live"] + 1


def test_r17_is_mostly_cleared_by_analysts():
    rules = {r["rule_id"]: r for r in feedback.summary()["rules"]}
    assert rules["R-17"]["clear_rate"] > 70
