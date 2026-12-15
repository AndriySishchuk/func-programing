from decimal import Decimal

from model import BankTransfer, CardPayment, CashPayment, Payment
from pretty import pretty

if __name__ == "__main__":
    payments: tuple[Payment, ...] = (
        CardPayment(Decimal("1000"), "UAH"),
        BankTransfer(Decimal("101"), "EUR"),
        CashPayment(Decimal("80"), "USD"),
    )
    for payment in payments:
        print(pretty(payment))
