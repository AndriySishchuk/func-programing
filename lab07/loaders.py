import csv
import json
from functools import singledispatch
from io import StringIO, TextIOBase
from operator import itemgetter
from pathlib import Path
from typing import Any

from models import Tariff


def parse(row: dict[str, Any]) -> Tariff:
    fields = itemgetter("name", "minutes", "data_gb", "sms", "price")
    name, minutes, data, sms, price = fields(row)
    return Tariff(
        name.strip(), int(str(minutes)), float(data), int(str(sms)), float(price)
    )


@singledispatch
def load_tariffs(source: object) -> list[Tariff]:
    raise TypeError("Непідтримуване джерело")


@load_tariffs.register(list)
@load_tariffs.register(tuple)
def from_rows(rows: list[Any] | tuple[Any, ...]) -> list[Tariff]:
    return [row if isinstance(row, Tariff) else parse(row) for row in rows]


def decode(text: str) -> list[Tariff]:
    text = text.lstrip("\ufeff").strip()
    if text.startswith(("[", "{")):
        rows = json.loads(text)
        return from_rows([rows] if isinstance(rows, dict) else rows)
    return from_rows(list(csv.DictReader(StringIO(text))))


@load_tariffs.register
def from_path(path: Path) -> list[Tariff]:
    return decode(path.read_text(encoding="utf-8-sig"))


@load_tariffs.register
def from_file(stream: TextIOBase) -> list[Tariff]:
    return decode(stream.read())


@load_tariffs.register
def from_string(text: str) -> list[Tariff]:
    if text.lstrip().startswith(("[", "{", "\ufeff")) or "\n" in text or "," in text:
        return decode(text)
    return from_path(Path(text))
