from collections.abc import Iterator
from itertools import accumulate, count
from operator import mul

from streams import (
    drop,
    fib_stream,
    first_n,
    moving_average,
    naturals,
    sliding_window,
    take,
)


def test_fib() -> None:
    assert take(8, fib_stream()) == [0, 1, 1, 2, 3, 5, 8, 13]


def test_drop() -> None:
    assert take(3, drop(5, naturals())) == [6, 7, 8]
    assert list(drop(5, [1])) == []


def test_windows() -> None:
    assert list(sliding_window("abc", 2)) == [("a", "b"), ("b", "c")]


def test_short() -> None:
    assert first_n([], 2, 5) == first_n([1], 2, 5) == []


def test_invalid() -> None:
    for k in (0, -1):
        try:
            first_n([1], k, 1)
        except ValueError:
            continue
        raise AssertionError(k)


def test_extrema() -> None:
    assert first_n([-3, -1, -1], 2, 9) == [(-1, -3, 2), (-1, -1, 0)]
    assert first_n([2.5], 1, 1) == [(2.5, 2.5, 0)]


def test_lazy() -> None:
    seen: list[int] = []

    def source() -> Iterator[int]:
        for x in count():
            seen.append(x)
            yield x

    it = source()
    assert first_n(it, 3, 0) == [] and not seen
    assert first_n(it, 3, 2) == [(2, 0, 2), (3, 1, 2)]
    assert seen == [0, 1, 2, 3]


def test_average() -> None:
    assert take(2, moving_average(count(), 2)) == [0.5, 1.5]


def test_prefixes() -> None:
    assert list(accumulate([2, 3, 4])) == [2, 5, 9]
    assert list(accumulate([2, 3, 4], mul)) == [2, 6, 24]
