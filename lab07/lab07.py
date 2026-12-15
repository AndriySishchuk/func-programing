from dataclasses import replace
from functools import partial, reduce
from operator import attrgetter, methodcaller
from typing import Any, Callable

from loaders import load_tariffs
from models import Tariff


def pipeline(value: Any, *funcs: Callable[[Any], Any]) -> Any:
    return reduce(lambda current, fn: fn(current), funcs, value)


def meets(t: Tariff, *, minutes: int, data_gb: float, sms: int) -> bool:
    return t.minutes >= minutes and t.data_gb >= data_gb and t.sms >= sms


def score(t: Tariff, *, wm: float, wd: float, ws: float) -> Tariff:
    points = wm * t.minutes + wd * t.data_gb + ws * t.sms
    return replace(t, score=points / t.price)


def clean_and_rank(
    path_or_str: object,
    top: int = 3,
    *,
    minutes: int = 300,
    data_gb: float = 10,
    sms: int = 50,
    weights: tuple[float, float, float] = (0.1, 5.0, 0.2),
) -> list[Tariff]:
    if min(top, minutes, data_gb, sms, *weights) < 0:
        raise ValueError("Від’ємні параметри відбору")
    eligible = partial(meets, minutes=minutes, data_gb=data_gb, sms=sms)
    evaluate = partial(score, wm=weights[0], wd=weights[1], ws=weights[2])
    ranked: list[Tariff] = pipeline(
        path_or_str,
        load_tariffs,
        partial(filter, eligible),
        partial(map, evaluate),
        partial(sorted, key=methodcaller("key")),
    )
    return ranked[:top]


summary = attrgetter("name", "price", "score")
