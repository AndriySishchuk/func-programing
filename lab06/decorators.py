"""Higher-order functions for the local demonstration."""

import time
from collections.abc import Callable
from functools import wraps
from random import random
from typing import Any, Concatenate, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")
Log = Callable[[str], None]


def authorized(
    service: Callable[[str], bool],
) -> Callable[[Callable[P, R]], Callable[Concatenate[str, P], R]]:
    """Check the first argument before invoking the wrapped function."""

    def decorate(fn: Callable[P, R]) -> Callable[Concatenate[str, P], R]:
        @wraps(fn)
        def wrapper(token: str, /, *args: P.args, **kwargs: P.kwargs) -> R:
            if not service(token):
                raise PermissionError("Access denied")
            return fn(*args, **kwargs)

        return wrapper

    return decorate


def retries(
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
    delay: float = 0,
    backoff: float = 1,
    jitter: float = 0,
    *,
    sleep: Callable[[float], None] = time.sleep,
    logger: Log = lambda _: None,
    noise: Callable[[], float] = random,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Retry only the specified failures within the attempt limit."""
    if attempts < 1 or min(delay, backoff, jitter) < 0:
        raise ValueError("Invalid retry parameters")

    def decorate(fn: Callable[P, R]) -> Callable[P, R]:
        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for i in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except exceptions:
                    if i + 1 == attempts:
                        raise
                    wait = delay * backoff**i + (noise() * jitter if jitter else 0)
                    logger(f"Retry after {wait:g} s")
                    if wait:
                        sleep(wait)
            raise AssertionError("Unreachable")

        return wrapper

    return decorate


def timed(
    label: str | None = None,
    unit: str = "ms",
    *,
    logger: Log = print,
    clock: Callable[[], float] = time.perf_counter,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Log elapsed time on both success and failure."""
    scale = {"s": 1, "ms": 1000, "us": 1000000}[unit]

    def decorate(fn: Callable[P, R]) -> Callable[P, R]:
        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start = clock()
            try:
                return fn(*args, **kwargs)
            finally:
                elapsed = (clock() - start) * scale
                logger(f"{label or fn.__name__}: {elapsed:.3f} {unit}")

        return wrapper

    return decorate


def cached(
    ttl: float | None = None, *, time_fn: Callable[[], float] = time.monotonic
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Cache pure functions with hashable arguments."""
    if ttl is not None and ttl < 0:
        raise ValueError("Negative TTL")

    def decorate(fn: Callable[P, R]) -> Callable[P, R]:
        store: dict[tuple[Any, ...], tuple[float, R]] = {}

        @wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = (args, tuple(sorted(kwargs.items())))
            if key in store:
                stamp, result = store[key]
                if ttl is None or time_fn() - stamp < ttl:
                    return result
            result = fn(*args, **kwargs)
            store[key] = (time_fn(), result)
            return result

        def invalidate(predicate: Callable[..., bool]) -> int:
            keys = [k for k in store if predicate(k[0], dict(k[1]))]
            for key in keys:
                del store[key]
            return len(keys)

        setattr(wrapper, "cache_clear", store.clear)
        setattr(wrapper, "cache_invalidate", invalidate)
        return wrapper

    return decorate
