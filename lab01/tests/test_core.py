from copy import deepcopy
from decimal import Decimal
from unittest import TestCase

from app import loyalty_discount, risk_factor, sample
from core import active_only, compose, final_premium, make_multiplier, make_processor


class TestPolicies(TestCase):
    def setUp(self) -> None:
        self.data = sample()
        self.process = make_processor(risk=risk_factor, discount=loyalty_discount)

    def test_referential_transparency(self) -> None:
        self.assertEqual(self.process(self.data), self.process(self.data))

    def test_no_mutation(self) -> None:
        before = deepcopy(self.data)
        result = self.process(self.data)
        result["policies"][0]["years"] = 99
        self.assertEqual(self.data, before)

    def test_callable_policies(self) -> None:
        process = make_processor(
            risk=lambda level: Decimal("2"),
            discount=lambda years: Decimal("0.25"),
        )
        self.assertEqual(process(self.data)["total"], Decimal("6900.00"))

    def test_active_only(self) -> None:
        rows = active_only(self.data)
        self.assertEqual([p["id"] for p in rows], [101, 102, 104])
        self.assertIsNot(rows[0], self.data[0])

    def test_report(self) -> None:
        report = self.process(self.data)
        self.assertEqual(report["count"], 3)
        self.assertEqual(report["total"], Decimal("5600.00"))
        amounts = [p["premium"] for p in report["policies"]]
        self.assertEqual(amounts, [1000, 1900, 2700])

    def test_discount_boundaries(self) -> None:
        rates = [loyalty_discount(y) for y in (4, 5, 9, 10)]
        self.assertEqual(rates, list(map(Decimal, ["0", ".05", ".05", ".10"])))

    def test_empty(self) -> None:
        for batch in ([], self.data[2:3]):
            self.assertEqual(self.process(batch), dict(count=0, policies=[], total=0))

    def test_composition(self) -> None:
        fn = compose(make_multiplier(Decimal(2)), lambda x: x + 1)
        self.assertEqual(fn(Decimal(3)), 8)

    def test_rounding(self) -> None:
        value = final_premium(Decimal("1.01"), Decimal("1.5"), Decimal(0))
        self.assertEqual(value, Decimal("1.52"))
