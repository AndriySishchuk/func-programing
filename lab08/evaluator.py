from decimal import ROUND_HALF_UP, Decimal
from typing import assert_never

from model import (
    BankTransfer,
    CardPayment,
    CashPayment,
    Payment,
    PaymentSource,
    Receipt,
)


def percent(source: PaymentSource, rate: str) -> Decimal:
    value = source.amount * Decimal(rate)
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def commission(payment: Payment) -> Decimal:
    match payment:
        case CardPayment():
            return percent(payment, "0.015")
        case BankTransfer():
            return percent(payment, "0.005")
        case CashPayment():
            return Decimal("0.00")
        case _:
            assert_never(payment)


def evaluate(payment: Payment) -> Receipt:
    fee = commission(payment)
    return Receipt(payment, fee, payment.amount + fee)
