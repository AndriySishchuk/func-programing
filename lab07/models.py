from dataclasses import dataclass
from functools import total_ordering
from math import isfinite


@total_ordering
@dataclass(frozen=True, eq=False)
class Tariff:
    name: str
    minutes: int
    data_gb: float
    sms: int
    price: float
    score: float = 0.0

    def __post_init__(self) -> None:
        values = self.minutes, self.data_gb, self.sms, self.price, self.score
        if not self.name.strip() or not all(isfinite(x) and x >= 0 for x in values):
            raise ValueError("Некоректні параметри тарифу")
        if self.price == 0:
            raise ValueError("Ціна має бути додатною")

    def key(self) -> tuple[float, float, str, int, float, int]:
        return (
        -self.score, self.price, self.name, -self.minutes, -self.data_gb, -self.sms
    )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Tariff):
            return NotImplemented
        return self.key() < other.key()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Tariff):
            return NotImplemented
        return self.key() == other.key()
