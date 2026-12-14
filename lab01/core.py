from decimal import ROUND_HALF_UP, Decimal
from typing import Callable, Literal, TypedDict

Risk = Literal["low", "medium", "high"]
RiskFn = Callable[[Risk], Decimal]
DiscountFn = Callable[[int], Decimal]


class Policy(TypedDict):
    id: int
    base: Decimal
    risk: Risk
    years: int
    active: bool


class PricedPolicy(Policy):
    factor: Decimal
    discount: Decimal
    premium: Decimal


class Report(TypedDict):
    policies: list[PricedPolicy]
    count: int
    total: Decimal


def active_only(policies: list[Policy]) -> list[Policy]:
    return [p.copy() for p in policies if p["active"]]


def make_multiplier(k: Decimal) -> Callable[[Decimal], Decimal]:
    return lambda amount: amount * k


def compose(
    f: Callable[[Decimal], Decimal], g: Callable[[Decimal], Decimal]
) -> Callable[[Decimal], Decimal]:
    return lambda x: f(g(x))


def final_premium(base: Decimal, factor: Decimal, discount: Decimal) -> Decimal:
    adjust = compose(make_multiplier(1 - discount), make_multiplier(factor))
    return adjust(base).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def price_policy(p: Policy, risk: RiskFn, discount: DiscountFn) -> PricedPolicy:
    k, d = risk(p["risk"]), discount(p["years"])
    return {**p, "factor": k, "discount": d, "premium": final_premium(p["base"], k, d)}


def summarize(rows: list[PricedPolicy]) -> Report:
    total = sum((p["premium"] for p in rows), Decimal("0.00"))
    return {"policies": rows, "count": len(rows), "total": total}


def process_policies_pure(
    policies: list[Policy], risk: RiskFn, discount: DiscountFn
) -> Report:
    return summarize([price_policy(p, risk, discount) for p in active_only(policies)])


def make_processor(
    *, risk: RiskFn, discount: DiscountFn
) -> Callable[[list[Policy]], Report]:
    return lambda policies: process_policies_pure(policies, risk, discount)
