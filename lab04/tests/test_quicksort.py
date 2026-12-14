from random import Random

from algorithms import quicksort


def test_quicksort_basic() -> None:
    for xs in ([], [1], [4, 4, 4], [0, -2, 3, -2], [3, 2, 1]):
        original = xs.copy()
        result = quicksort(xs)
        assert result == sorted(original)
        assert xs == original
        assert result is not xs


def test_quicksort_random() -> None:
    rng = Random(13)
    for size in range(60):
        xs = [rng.randint(-10, 10) for _ in range(size)]
        assert quicksort(xs) == sorted(xs)
