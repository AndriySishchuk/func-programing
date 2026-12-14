from functools import reduce
from typing import Callable, Iterable, NotRequired, TypedDict, TypeVar


class Record(TypedDict):
    id: int
    sender: str
    region: str
    delivery_parts: list[float]
    total: NotRequired[float]


class Stats(TypedDict):
    count: int
    delivery_sum: float
    avg_delivery: float


T = TypeVar("T")
Step = Callable[[Iterable[Record]], Iterable[Record]]


def compose(*funcs: Callable[[T], T]) -> Callable[[T], T]:
    def apply(value: T) -> T:
        for fn in reversed(funcs):
            value = fn(value)
        return value

    return apply


def pipe(*funcs: Callable[[T], T]) -> Callable[[T], T]:
    return compose(*reversed(funcs))


def with_total() -> Step:
    def price(r: Record) -> Record:
        parts = r["delivery_parts"].copy()
        return {**r, "delivery_parts": parts, "total": sum(parts, 0.0)}

    return lambda rows: map(price, rows)


def boost_region(region: str, factor: float) -> Step:
    def adjust(r: Record) -> Record:
        k = factor if r["region"] == region else 1.0
        return {**r, "total": round(r["total"] * k, 2)}

    return lambda rows: map(adjust, rows)


def min_delivery(threshold: float) -> Step:
    return lambda rows: filter(lambda r: r["total"] >= threshold, rows)


def sort_by_total_desc() -> Step:
    return lambda rows: sorted(rows, key=lambda r: (-r["total"], r["id"]))


def take(n: int) -> Step:
    if n < 0:
        raise ValueError("Top-N must be nonnegative")
    return lambda rows: list(rows)[:n]


def build_pipeline(
    top_n: int = 3, region: str = "Захід", factor: float = 1.2, threshold: float = 100.0
) -> Step:
    if factor < 0 or threshold < 0:
        raise ValueError("Factor and threshold must be nonnegative")
    return pipe(
        with_total(),
        boost_region(region, factor),
        min_delivery(threshold),
        sort_by_total_desc(),
        take(top_n),
    )


def reduce_stats(rows: Iterable[Record]) -> Stats:
    def add(acc: tuple[int, float], r: Record) -> tuple[int, float]:
        return acc[0] + 1, acc[1] + r["total"]

    count, amount = reduce(add, rows, (0, 0.0))
    return {
        "count": count,
        "delivery_sum": round(amount, 2),
        "avg_delivery": round(amount / count, 2) if count else 0.0,
    }
