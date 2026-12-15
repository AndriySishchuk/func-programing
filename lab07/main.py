from pathlib import Path

from lab07 import clean_and_rank, summary

if __name__ == "__main__":
    path = Path(__file__).with_name("sample_data.json")
    print("Мінімум: 300 хв, 10 ГБ, 50 SMS")
    for i, plan in enumerate(clean_and_rank(path), 1):
        name, price, points = summary(plan)
        print(f"{i}. {name}: {price:.2f} грн, score = {points:.4f}")
