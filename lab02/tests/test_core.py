from copy import deepcopy

from core import Record, build_pipeline, compose, pipe, reduce_stats


def sample() -> list[Record]:
    return [
        Record(id=4, sender="A", region="East", delivery_parts=[120, 60]),
        Record(id=2, sender="B", region="West", delivery_parts=[100, 50]),
        Record(id=1, sender="C", region="West", delivery_parts=[80, 20]),
        Record(id=3, sender="D", region="East", delivery_parts=[30]),
    ]


def test_top_n() -> None:
    rows = list(build_pipeline(2, "West", 1.2, 100)(sample()))
    assert [r["id"] for r in rows] == [2, 4]
    assert [r["total"] for r in rows] == [180, 180]


def test_no_mutation() -> None:
    rows = sample()
    before = deepcopy(rows)
    result = list(build_pipeline(4, "West", 1.2, 0)(rows))
    result[0]["delivery_parts"].append(5)
    assert rows == before


def test_reduce_stats() -> None:
    rows = build_pipeline(3, "West", 1.2, 100)(sample())
    assert reduce_stats(rows) == {"count": 3, "delivery_sum": 480, "avg_delivery": 160}


def test_composition() -> None:
    def inc(x: int) -> int:
        return x + 1

    def double(x: int) -> int:
        return x * 2

    assert compose(inc, double)(3) == 7
    assert pipe(inc, double)(3) == 8


def test_threshold_after_boost() -> None:
    rows = build_pipeline(10, "West", 1.2, 120)(iter(sample()))
    assert [r["id"] for r in rows] == [2, 4, 1]


def test_empty() -> None:
    assert reduce_stats([]) == {"count": 0, "delivery_sum": 0, "avg_delivery": 0}
    assert list(build_pipeline(0)(sample())) == []
    assert list(build_pipeline(threshold=999)(sample())) == []


def test_empty_parts() -> None:
    rows = [Record(id=5, sender="E", region="West", delivery_parts=[])]
    assert list(build_pipeline(threshold=0)(rows))[0]["total"] == 0


def test_negative_top() -> None:
    try:
        build_pipeline(-1)
    except ValueError:
        return
    raise AssertionError("Negative top_n must fail")
