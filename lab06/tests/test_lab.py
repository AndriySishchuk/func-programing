from contextlib import suppress
from inspect import unwrap

from closures import make_counter, make_logger, make_validator
from decorators import authorized, cached, retries, timed


def test_state() -> None:
    a, b = make_counter(10), make_counter()
    assert (a(), b(), a()) == (11, 1, 12)
    log: list[str] = []
    make_logger("test", log.append)("ok")
    assert log == ["test ok"]


def test_access() -> None:
    seen: list[int] = []

    @authorized(make_validator(["sample"]))
    def read(i: int) -> int:
        """Read one item."""
        seen.append(i)
        return i

    assert read("sample", i=4) == 4
    for token in ("", "invalid"):
        with suppress(PermissionError):
            read(token, 2)
            raise AssertionError
    assert seen == [4]
    assert read.__name__ == "read" and read.__doc__ == "Read one item."
    assert getattr(read, "__wrapped__") is unwrap(read)


def test_composition() -> None:
    waits: list[float] = []
    count = make_counter()

    @retries(3, (TimeoutError,), delay=1, backoff=2, sleep=waits.append)
    def check(token: str) -> bool:
        if count() < 3:
            raise TimeoutError
        return token == "sample"

    @authorized(check)
    def run() -> int:
        return 13

    assert run("sample") == 13 and waits == [1, 2]


def test_limit() -> None:
    calls = make_counter()

    @retries(2, (TimeoutError,))
    def fail() -> None:
        raise TimeoutError(calls())

    try:
        fail()
    except TimeoutError as error:
        assert error.args == (2,)
        return
    raise AssertionError


def test_parameters() -> None:
    for factory in (lambda: retries(0), lambda: cached(-1)):
        with suppress(ValueError):
            factory()
            raise AssertionError


def test_timing() -> None:
    times = iter([1.0, 1.25])
    log: list[str] = []

    @timed(clock=times.__next__, logger=log.append)
    def fail() -> None:
        raise ValueError

    with suppress(ValueError):
        fail()
    assert log == ["fail: 250.000 ms"]


def test_cache() -> None:
    t = 0.0
    count = make_counter()

    @cached(ttl=1, time_fn=lambda: t)
    def f(x: int) -> int:
        return x + count()

    assert f(2) == f(2) == 3
    t = 1
    assert f(2) == 4
    assert getattr(f, "cache_invalidate")(lambda a, kw: a == (2,)) == 1
    assert f(2) == 5
    getattr(f, "cache_clear")()
    assert f(2) == 6


def test_metadata() -> None:
    def original() -> int:
        """Example."""
        return 1

    for wrapper in (cached()(original), timed()(original), retries()(original)):
        assert wrapper.__name__ == "original"
        assert wrapper.__doc__ == "Example."
        assert getattr(wrapper, "__wrapped__") is original
