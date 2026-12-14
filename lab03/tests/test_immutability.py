from dataclasses import FrozenInstanceError
from decimal import Decimal
from operator import setitem
from typing import Any, cast
from types import MappingProxyType
from unittest import TestCase

from core import (
    add_coverage,
    add_risk,
    apply_discount,
    calculate_premium,
    recalculate_premium,
)
from model import Coverage, Policy


class TestPolicy(TestCase):
    def test_no_mutation(self) -> None:
        p = Policy(1)
        c = Coverage("Home", Decimal("1000"))
        q = add_coverage(p, c)
        self.assertIsNot(p, q)
        self.assertEqual(p.coverages, ())
        self.assertEqual(q.coverages, (c,))
        self.assertEqual(q, add_coverage(p, c))

    def test_frozen(self) -> None:
        with self.assertRaises(FrozenInstanceError):
            setattr(Policy(1), "id", 2)

    def test_read_only(self) -> None:
        source = {"name": "A"}
        p = Policy(1, client_meta=source)
        source["name"] = "B"
        self.assertEqual(p.client_meta["name"], "A")
        self.assertIsInstance(p.client_meta, MappingProxyType)
        with self.assertRaises(TypeError):
            setitem(cast(Any, p.client_meta), "name", "C")

    def test_nested_meta(self) -> None:
        names = ["A"]
        p = Policy(1, client_meta={"data": {"names": names, "ids": {1}}})
        names.append("B")
        expected = {"names": ("A",), "ids": frozenset({1})}
        self.assertEqual(p.client_meta["data"], expected)

    def test_hashable(self) -> None:
        p = Policy(1, client_meta={"name": "A"})
        index = {p: 1}
        self.assertEqual(index[Policy(1, client_meta={"name": "A"})], 1)
        self.assertNotEqual(p, Policy(1, client_meta={"name": "B"}))
        self.assertEqual(index[p], 1)

    def test_unique_risks(self) -> None:
        p = Policy(1)
        q = add_risk(p, "Flood")
        self.assertEqual(p.risks, frozenset())
        self.assertEqual(q, add_risk(q, "Flood"))
        self.assertIsNot(q, add_risk(q, "Flood"))

    def test_premium(self) -> None:
        p = Policy(1, (Coverage("A", Decimal(1500)),))
        q = add_risk(p, "Flood")
        r = apply_discount(q, Decimal("0.05"))
        self.assertEqual(recalculate_premium(p), 1500)
        self.assertEqual(recalculate_premium(q), 1650)
        self.assertEqual(recalculate_premium(r), Decimal("1567.50"))
        self.assertEqual(q.discount, 0)

    def test_cache(self) -> None:
        calculate_premium.cache_clear()
        p = Policy(1)
        self.assertEqual(recalculate_premium(p), 0)
        self.assertEqual(recalculate_premium(p), 0)
        self.assertEqual(calculate_premium.cache_info().hits, 1)
        recalculate_premium(add_risk(p, "Flood"))
        self.assertEqual(calculate_premium.cache_info().misses, 2)

    def test_invalid(self) -> None:
        with self.assertRaises(ValueError):
            apply_discount(Policy(1), Decimal("1.1"))
        with self.assertRaises(ValueError):
            Coverage("A", Decimal("-1"))
