from dataclasses import FrozenInstanceError
from decimal import Decimal
from unittest import TestCase

from evaluator import commission, evaluate
from model import BankTransfer, CardPayment, CashPayment, Receipt
from pretty import pretty


class PaymentTests(TestCase):
    def test_card(self) -> None:
        p = CardPayment(Decimal("1000"), "UAH")
        self.assertEqual(commission(p), Decimal("15.00"))
        self.assertIn("1015.00 UAH", pretty(p))

    def test_transfer(self) -> None:
        p = BankTransfer(Decimal("101"), "EUR")
        self.assertEqual(commission(p), Decimal("0.51"))
        self.assertIn("Банківський переказ", pretty(p))

    def test_cash(self) -> None:
        p = CashPayment(Decimal("80"), "USD")
        self.assertEqual(evaluate(p).total, p.amount)
        self.assertIn("Готівка", pretty(p))

    def test_nested(self) -> None:
        p = CardPayment(Decimal("2"), "UAH")
        receipt = evaluate(p)
        match receipt:
            case Receipt(CardPayment(amount=a), fee, total):
                self.assertEqual(total, a + fee)
            case _:
                self.fail("Помилкова структура")
        self.assertEqual(evaluate(p), receipt)
        with self.assertRaises(FrozenInstanceError):
            setattr(receipt.payment, "amount", Decimal("1"))

    def test_invalid(self) -> None:
        for value in ("0", "-1", "0.001", "NaN", "Infinity"):
            with self.assertRaises(ValueError):
                CashPayment(Decimal(value), "USD")

    def test_cent(self) -> None:
        p = BankTransfer(Decimal("0.01"), "EUR")
        self.assertEqual(commission(p), Decimal("0.00"))
