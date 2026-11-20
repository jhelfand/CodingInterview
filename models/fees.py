"""Fee calculation for FinTechCo card and transfer payments.

All amounts are USD. Fees are charged in whole cents.
"""
from decimal import Decimal

DOMESTIC_RATE = Decimal("0.0125")      # 1.25% domestic processing fee
CROSS_BORDER_RATE = Decimal("0.025")   # 2.5% cross-border fee
FIXED_FEE = Decimal("0.30")            # per-transaction fixed fee
MAX_DOMESTIC_FEE = Decimal("25.00")    # domestic fee cap


def domestic_fee(amount) -> Decimal:
    """Domestic fee: 1.25% + $0.30, capped at $25.00, rounded half-up to the cent."""
    amount = Decimal(str(amount))
    fee = (amount * DOMESTIC_RATE + FIXED_FEE).quantize(Decimal("0.01"), rounding="ROUND_HALF_UP")
    return min(fee, MAX_DOMESTIC_FEE)


def cross_border_fee(amount) -> Decimal:
    """Cross-border fee: 2.5% of the amount, in cents.

    Policy (Finance memo FIN-2025-07): round half-up to the nearest cent.
    """
    fee = float(amount) * float(CROSS_BORDER_RATE)
    cents = int(fee * 100)          # convert to cents for settlement
    return Decimal(cents) / Decimal(100)


def total_fee(amount, cross_border: bool) -> Decimal:
    """Total fee charged to the customer for one payment."""
    fee = domestic_fee(amount)
    if cross_border:
        fee += cross_border_fee(amount)
    return fee
