from copy import deepcopy
from decimal import Decimal

import pytest

from app import loyalty_discount, risk_factor, sample
from core import Policy, make_processor, process_policies_pure


@pytest.fixture
def sample_policies() -> list[Policy]:
    return sample()


def test_referential_transparency(sample_policies: list[Policy]) -> None:
    process = make_processor(risk=risk_factor, discount=loyalty_discount)
    assert process(sample_policies) == process(deepcopy(sample_policies))


def test_no_input_mutation(sample_policies: list[Policy]) -> None:
    original = deepcopy(sample_policies)
    result = process_policies_pure(sample_policies, risk_factor, loyalty_discount)
    assert sample_policies == original
    assert all(row is not p for row in result["policies"] for p in sample_policies)


def test_callable_policies_and_factory(sample_policies: list[Policy]) -> None:
    process = make_processor(
        risk=lambda level: Decimal("1.2") if level == "high" else Decimal("1"),
        discount=lambda years: Decimal("0.20") if years >= 5 else Decimal("0"),
    )
    report = process(sample_policies)
    assert [p["id"] for p in report["policies"]] == [101, 102, 104]
    assert report["total"] == Decimal("4200.00")
