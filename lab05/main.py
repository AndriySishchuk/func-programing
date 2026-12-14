from itertools import accumulate, cycle
from operator import mul

from streams import drop, fib_stream, first_n, moving_average, naturals, take


def main() -> None:
    data = [4, -2, 7, 7, 1, 9]
    print("Observations", data)
    for i, row in enumerate(first_n(cycle(data), 3, 5), 1):
        print(i, row)
    print("Averages", list(moving_average(data, 3)))
    print("Fibonacci", take(8, fib_stream()))
    print("After 5", take(4, drop(5, naturals())))
    print("Sums", list(accumulate(data)))
    print("Products", list(accumulate(data, mul)))


if __name__ == "__main__":
    main()
