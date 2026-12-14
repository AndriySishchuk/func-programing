"""Small factories with independent state."""

from collections.abc import Callable, Iterable


def make_counter(start: int = 0) -> Callable[[], int]:
    def inc() -> int:
        nonlocal start
        start += 1
        return start

    return inc


def make_logger(
    prefix: str, sink: Callable[[str], None] = print
) -> Callable[[str], None]:
    def log(message: str) -> None:
        sink(f"{prefix} {message}")

    return log


def make_validator(tokens: Iterable[str]) -> Callable[[str], bool]:
    """Capture a snapshot of synthetic classroom values."""
    allowed = frozenset(tokens)

    def check(token: str) -> bool:
        return bool(token) and token in allowed

    return check
