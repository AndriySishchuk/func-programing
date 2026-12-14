import argparse
import json
from pathlib import Path

from core import Record, build_pipeline, reduce_stats


def run() -> None:
    parser = argparse.ArgumentParser(description="Рейтинг вартості доставки")
    default = Path(__file__).with_name("sample_data.json")
    parser.add_argument("--data", type=Path, default=default)
    parser.add_argument("--top", type=int, default=3)
    parser.add_argument("--boost-region", "--region", default="Захід")
    parser.add_argument("--factor", type=float, default=1.2)
    parser.add_argument("--threshold", type=float, default=100.0)
    args = parser.parse_args()
    try:
        rows: list[Record] = json.loads(args.data.read_text(encoding="utf-8"))
        process = build_pipeline(
            args.top, args.boost_region, args.factor, args.threshold
        )
        ranking = list(process(rows))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.error(str(error))

    for row in ranking:
        print(f'{row["id"]}  {row["sender"]}  {row["region"]}  {row["total"]:.2f} грн')
    print(json.dumps(reduce_stats(ranking), ensure_ascii=False))


if __name__ == "__main__":
    run()
