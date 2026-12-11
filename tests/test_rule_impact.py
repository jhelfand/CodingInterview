from analytics.rule_impact import rule_impact


def test_overall_false_positive_rate_rises_after_change():
    o = rule_impact()["overall"]
    assert o["fp_rate_after"] > o["fp_rate_before"]


def test_r17_drives_the_increase():
    rules = {r["rule_id"]: r for r in rule_impact()["rules"]}
    deltas = {k: v["fp_per_1k_after"] - v["fp_per_1k_before"] for k, v in rules.items()}
    assert max(deltas, key=deltas.get) == "R-17"


def test_every_rule_is_reported():
    assert [r["rule_id"] for r in rule_impact()["rules"]] == ["R-04", "R-09", "R-12", "R-17"]
