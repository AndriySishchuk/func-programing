from unittest import TestCase

from algorithms import fib, fib_iter


def test_fib_small() -> None:
    assert [fib(i) for i in range(10)] == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


def test_fib_iter_matches() -> None:
    assert all(fib(i) == fib_iter(i) for i in range(50))


def test_cache_clear() -> None:
    fib.cache_clear()
    assert fib.cache_info().currsize == 0
    assert fib(10) == fib(10) == 55
    assert fib.cache_info().hits > 0


def test_negative() -> None:
    for fn in (fib, fib_iter):
        with TestCase().assertRaises(ValueError):
            fn(-1)
