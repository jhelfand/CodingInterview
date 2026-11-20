"""A simple, explainable fraud risk score (stand-in for the production model)."""

HIGH_RISK_MCC = {"6051", "7995", "4829"}  # quasi-cash, gambling, money transfer


def model_score(payment, triggered_rules) -> float:
    """Return a risk score between 0 and 1."""
    score = 0.05
    if payment.amount > 5000:
        score += 0.25
    if payment.cross_border:
        score += 0.15
    if payment.merchant_category in HIGH_RISK_MCC:
        score += 0.25
    score += 0.1 * len(triggered_rules)
    return min(score, 1.0)
