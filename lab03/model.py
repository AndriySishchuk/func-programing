from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from types import MappingProxyType


def freeze(obj: object) -> object:
    """Freeze nested containers with immutable scalar leaves."""
    if isinstance(obj, Mapping):
        return MappingProxyType({key: freeze(val) for key, val in obj.items()})
    if isinstance(obj, (list, tuple)):
        return tuple(freeze(val) for val in obj)
    if isinstance(obj, (set, frozenset)):
        return frozenset(freeze(val) for val in obj)
    if isinstance(obj, (str, bytes, int, float, Decimal, type(None))):
        return obj
    raise TypeError("Unsupported metadata value")


@dataclass(frozen=True, slots=True)
class Coverage:
    name: str
    cost: Decimal

    def __post_init__(self) -> None:
        if not self.cost.is_finite() or self.cost < 0:
            raise ValueError("Invalid coverage cost")


@dataclass(frozen=True, slots=True)
class Policy:
    id: int
    coverages: tuple[Coverage, ...] = ()
    risks: frozenset[str] = frozenset()
    client_meta: Mapping[str, object] = field(default_factory=dict, hash=False)
    discount: Decimal = Decimal(0)

    def __post_init__(self) -> None:
        if not self.discount.is_finite() or not 0 <= self.discount <= 1:
            raise ValueError("Discount must be between 0 and 1")
        copied = {k: freeze(v) for k, v in self.client_meta.items()}
        object.__setattr__(self, "client_meta", MappingProxyType(copied))
        object.__setattr__(self, "coverages", tuple(self.coverages))
        object.__setattr__(self, "risks", frozenset(self.risks))
