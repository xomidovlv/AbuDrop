"""Exact Decimal commission calculation (stdlib only, no floating-point arithmetic)."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

HUNDRED = Decimal("100")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class CommissionBreakdown:
    gross_amount: Decimal
    commission_rate: Decimal
    commission_amount: Decimal
    seller_net_amount: Decimal


def calculate_commission(
    gross_amount: Decimal,
    commission_rate: Decimal = Decimal("5.00"),
    *,
    enabled: bool = True,
    min_commission: Decimal | None = None,
    max_commission: Decimal | None = None,
) -> CommissionBreakdown:
    if gross_amount < Decimal("0"):
        raise ValueError("gross_amount cannot be negative")
    if commission_rate < Decimal("0") or commission_rate > HUNDRED:
        raise ValueError("commission_rate must be between 0 and 100")

    gross = gross_amount.quantize(CENT, rounding=ROUND_HALF_UP)
    if not enabled or commission_rate == Decimal("0"):
        return CommissionBreakdown(
            gross_amount=gross,
            commission_rate=Decimal("0.00"),
            commission_amount=Decimal("0.00"),
            seller_net_amount=gross,
        )

    fee = (gross * commission_rate / HUNDRED).quantize(CENT, rounding=ROUND_HALF_UP)
    if min_commission is not None and fee < min_commission:
        fee = min_commission.quantize(CENT, rounding=ROUND_HALF_UP)
    if max_commission is not None and fee > max_commission:
        fee = max_commission.quantize(CENT, rounding=ROUND_HALF_UP)
    if fee > gross:
        fee = gross

    seller_net = (gross - fee).quantize(CENT, rounding=ROUND_HALF_UP)
    return CommissionBreakdown(
        gross_amount=gross,
        commission_rate=commission_rate.quantize(CENT, rounding=ROUND_HALF_UP),
        commission_amount=fee,
        seller_net_amount=seller_net,
    )
