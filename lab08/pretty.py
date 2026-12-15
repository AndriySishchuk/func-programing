from typing import assert_never

from evaluator import evaluate
from model import BankTransfer, CardPayment, CashPayment, Payment


def pretty(payment: Payment) -> str:
    match payment:
        case CardPayment():
            label = "Картка"
        case BankTransfer():
            label = "Банківський переказ"
        case CashPayment():
            label = "Готівка"
        case _:
            assert_never(payment)
    result = evaluate(payment)
    return (
        f"{label}: {payment.amount:.2f} {payment.currency}\n"
        f"Комісія: {result.fee:.2f}, разом: {result.total:.2f} {payment.currency}"
    )
