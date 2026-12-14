from decimal import Decimal

from core import Policy, Report, Risk, make_processor


def risk_factor(level: Risk) -> Decimal:
    return Decimal({"low": "1.00", "medium": "1.25", "high": "1.50"}[level])


def loyalty_discount(years: int) -> Decimal:
    if years >= 10:
        return Decimal("0.10")
    if years >= 5:
        return Decimal("0.05")
    return Decimal("0")


def sample() -> list[Policy]:
    return [
        Policy(id=101, base=Decimal("1000"), risk="low", years=2, active=True),
        Policy(id=102, base=Decimal("1600"), risk="medium", years=5, active=True),
        Policy(id=103, base=Decimal("3000"), risk="high", years=8, active=False),
        Policy(id=104, base=Decimal("2000"), risk="high", years=10, active=True),
    ]


def render_report(report: Report) -> None:
    print("Поліс    База, грн    Коеф.    Знижка    Премія, грн")
    for p in report["policies"]:
        print(
            f'{p["id"]:5} {p["base"]:12.2f} {p["factor"]:8.2f}'
            f' {p["discount"]:9.0%} {p["premium"]:14.2f}'
        )
    print(f'Активних полісів: {report["count"]}')
    print(f'Сума страхових премій: {report["total"]:.2f} грн')


def run() -> None:
    process = make_processor(risk=risk_factor, discount=loyalty_discount)
    render_report(process(sample()))


if __name__ == "__main__":
    run()
