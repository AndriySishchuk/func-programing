from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache

from model import Coverage, Policy


def add_coverage(policy: Policy, coverage: Coverage) -> Policy:
    return replace(policy, coverages=policy.coverages + (coverage,))


def add_risk(policy: Policy, risk: str) -> Policy:
    if not risk.strip():
        raise ValueError("Risk cannot be blank")
    return replace(policy, risks=policy.risks | frozenset((risk.strip(),)))


def apply_discount(policy: Policy, rate: Decimal) -> Policy:
    return replace(policy, discount=rate)


@lru_cache(maxsize=256)
def calculate_premium(
    coverages: tuple[Coverage, ...], risks: frozenset[str], discount: Decimal
) -> Decimal:
    base = sum((item.cost for item in coverages), Decimal(0))
    factor = 1 + Decimal("0.10") * len(risks)
    amount = base * factor * (1 - discount)
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def recalculate_premium(policy: Policy) -> Decimal:
    return calculate_premium(policy.coverages, policy.risks, policy.discount)
