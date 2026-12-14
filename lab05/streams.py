"""Lazy transformations for finite and infinite observations."""

from collections import deque
from collections.abc import Iterable, Iterator
from itertools import count, islice, starmap
from typing import NamedTuple, TypeVar

T = TypeVar("T")


def fib_stream() -> Iterator[int]:
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def naturals(start: int = 1) -> Iterator[int]:
    yield from count(start)


def take(n: int, it: Iterable[T]) -> list[T]:
    return list(islice(it, n))


def drop(n: int, it: Iterable[T]) -> Iterator[T]:
    return islice(it, n, None)


def sliding_window(it: Iterable[T], k: int) -> Iterator[tuple[T, ...]]:
    """Yield immutable snapshots of every complete window."""
    if k <= 0:
        raise ValueError("k must be positive")
    source = iter(it)
    window = deque(islice(source, k), maxlen=k)
    if len(window) < k:
        return
    yield tuple(window)
    for item in source:
        window.append(item)
        yield tuple(window)


def moving_average(it: Iterable[float], k: int) -> Iterator[float]:
    return (sum(w) / k for w in sliding_window(it, k))


class Stats(NamedTuple):
    maximum: float
    minimum: float
    spread: float


def summarize(*values: float) -> Stats:
    high, low = max(values), min(values)
    return Stats(high, low, high - low)


def window_stats(it: Iterable[float], k: int) -> Iterator[Stats]:
    """Compute max, min and range without reading the next window."""
    return starmap(summarize, sliding_window(it, k))


def first_n(it: Iterable[float], k: int, n: int) -> list[Stats]:
    return take(n, window_stats(it, k))
