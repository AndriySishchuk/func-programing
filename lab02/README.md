# Лабораторна робота № 2. Доставка посилок
Варіант 13 · Сищук Андрій Леонідович · ФЕП-22 · 2 курс

## Мета
Побудувати конвеєр обробки записів без мутацій за допомогою функцій вищого порядку, lambda, map, filter і reduce.

## Структура
- core.py — Record, Stats, compose, pipe, build_pipeline та reduce_stats.
- main.py і app.py — запуск, читання JSON, аргументи CLI та виведення.
- sample_data.json — приклад з п’ятьма посилками.
- tests/test_core.py — вісім тестів pytest.
- pyproject.toml і requirements.txt — конфігурація та залежності.
- report/lab2.pdf — звіт.

## Запуск із каталогу lab02 (Python 3.11+)
```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# Linux або macOS замість попередньої команди
# source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --data sample_data.json --top 3 --boost-region Захід --factor 1.2 --threshold 100
python app.py --top 2
python -m pytest -q
python -m black --check .
python -m ruff check .
python -m mypy core.py app.py main.py tests/test_core.py
```

## Алгоритм
Вхід — JSON-масив з унікальним цілим id, рядками sender та region і списком невід’ємних сум delivery_parts у гривнях. Сума складових множиться на коефіцієнт лише для вибраного регіону, округлюється до копійок і порівнюється з порогом включно. Сортування за спаданням total, потім за зростанням id. Статистика обчислюється для Top-N. За замовчуванням це №102, №104, №101. count = 3, delivery_sum = 480, avg_delivery = 160. Для порожнього рейтингу всі показники дорівнюють нулю.
