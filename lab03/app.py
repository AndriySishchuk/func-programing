from decimal import Decimal

from core import add_coverage, add_risk, apply_discount, recalculate_premium
from model import Coverage, Policy


def run() -> None:
    original = Policy(13, client_meta={"client": "Клієнт 13"})
    home = add_coverage(original, Coverage("Житло", Decimal(1000)))
    full = add_coverage(home, Coverage("Майно", Decimal(500)))
    insured = add_risk(full, "Затоплення")
    final = apply_discount(insured, Decimal("0.05"))
    for p in (original, home, full, insured, final):
        print(
            f"Покриттів: {len(p.coverages)}, ризиків: {len(p.risks)}, "
            f"знижка: {p.discount:.0%}, премія: {recalculate_premium(p)} грн"
        )
    print(f"Початкова премія після оновлень: {recalculate_premium(original)} грн")


if __name__ == "__main__":
    run()
