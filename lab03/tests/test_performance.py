from decimal import Decimal

from core import add_coverage, calculate_premium, recalculate_premium
from model import Coverage, Policy


def test_mutable_updates() -> None:
    item = Coverage("A", Decimal(10))
    for _ in range(1000):
        rows: list[Coverage] = []
        for _ in range(20):
            rows.append(item)
        assert len(rows) == 20


def test_immutable_updates() -> None:
    item = Coverage("A", Decimal(10))
    for _ in range(1000):
        policy = Policy(1)
        for _ in range(20):
            policy = add_coverage(policy, item)
        assert len(policy.coverages) == 20


def test_cache_hits() -> None:
    p = Policy(1, (Coverage("A", Decimal(100)),))
    calculate_premium.cache_clear()
    for _ in range(10000):
        assert recalculate_premium(p) == 100
    assert calculate_premium.cache_info().hits == 9999
