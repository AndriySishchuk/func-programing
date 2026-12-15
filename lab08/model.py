from dataclasses import dataclass
from decimal import Decimal
from typing import Literal, Protocol, TypeAlias

Currency: TypeAlias = Literal["UAH", "USD", "EUR"]


class PaymentSource(Protocol):
    @property
    def amount(self) -> Decimal: ...

    @property
    def currency(self) -> Currency: ...


@dataclass(frozen=True)
class PaymentData:
    amount: Decimal
    currency: Currency

    def __post_init__(self) -> None:
        if not self.amount.is_finite() or self.amount <= 0:
            raise ValueError("Сума має бути додатною")
        if self.amount != self.amount.quantize(Decimal("0.01")):
            raise ValueError("Зайві дробові розряди")
        if self.currency not in ("UAH", "USD", "EUR"):
            raise ValueError("Невідома валюта")


@dataclass(frozen=True)
class CardPayment(PaymentData):
    pass


@dataclass(frozen=True)
class BankTransfer(PaymentData):
    pass


@dataclass(frozen=True)
class CashPayment(PaymentData):
    pass


Payment: TypeAlias = CardPayment | BankTransfer | CashPayment


@dataclass(frozen=True)
class Receipt:
    payment: Payment
    fee: Decimal
    total: Decimal
