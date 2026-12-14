from closures import make_counter, make_logger, make_validator
from decorators import authorized, retries, timed


def main() -> None:
    check = make_validator(["demo"])
    calls = make_counter()
    log = make_logger("[lab06]")
    ticks = iter([0.0, 0.025, 1.0, 1.005])

    @timed(clock=ticks.__next__, logger=log)
    @retries(attempts=2, exceptions=(TimeoutError,), logger=log)
    def service(token: str) -> bool:
        if calls() == 1:
            raise TimeoutError
        return check(token)

    @authorized(service)
    def report(number: int) -> str:
        return f"Report {number}"

    print(report("demo", 13))
    try:
        print(report("unknown", 13))
    except PermissionError as error:
        print(error)


if __name__ == "__main__":
    main()
