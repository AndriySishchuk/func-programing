from functools import partial
from io import StringIO
from pathlib import Path
from unittest import TestCase

from lab07 import clean_and_rank, pipeline, score, summary
from loaders import load_tariffs
from models import Tariff

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "sample_data.csv"
JSON = ROOT / "sample_data.json"


class TariffTests(TestCase):
    def test_pipeline(self) -> None:
        self.assertEqual(pipeline(5), 5)
        self.assertEqual(pipeline(-3, abs, str), "3")

    def test_sources(self) -> None:
        expected = load_tariffs(JSON)
        for path in (CSV, JSON):
            text = path.read_text(encoding="utf-8")
            for source in (path, str(path), text, StringIO(text), expected):
                self.assertEqual(load_tariffs(source), expected)
            with path.open(encoding="utf-8") as stream:
                self.assertEqual(load_tariffs(stream), expected)
        with self.assertRaises(TypeError):
            load_tariffs(42)

    def test_partial_operator(self) -> None:
        tariff = Tariff("A", 300, 10, 50, 100)
        rate = partial(score, wm=0, wd=10, ws=0)
        self.assertEqual(summary(rate(tariff)), ("A", 100, 1))
        self.assertEqual(tariff.score, 0)

    def test_order(self) -> None:
        a = Tariff("A", 300, 10, 50, 100)
        b = Tariff("B", 300, 10, 50, 100)
        self.assertTrue(a == a and a != b and a < b and a <= b)
        self.assertTrue(b > a and b >= a and a >= a)
        self.assertIs(a.__eq__(1), NotImplemented)
        self.assertIs(a.__lt__(1), NotImplemented)

    def test_rank(self) -> None:
        result = clean_and_rank(CSV)
        self.assertEqual([t.name for t in result], ["Max", "Talk", "Plus"])
        self.assertEqual(clean_and_rank(JSON, 1), result[:1])
        self.assertEqual(clean_and_rank([], 0), [])
        self.assertEqual(clean_and_rank(CSV, minutes=2000), [])

    def test_errors(self) -> None:
        with self.assertRaises(ValueError):
            clean_and_rank([], -1)
        with self.assertRaises(ValueError):
            Tariff("A", 1, 1, 1, 0)
