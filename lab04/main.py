import sys
from statistics import median
from timeit import repeat

from algorithms import (
    Node,
    bfs_level_order,
    dfs_preorder_iter,
    fib,
    fib_iter,
    inorder,
    is_palindrome,
    longest_palindrome,
    longest_palindrome_iter,
    palindrome_range,
    postorder,
    preorder,
    quicksort,
)


def benchmark() -> None:
    text = "абвг" * 20

    def cold() -> str:
        palindrome_range.cache_clear()
        return longest_palindrome(text)

    def iterative() -> str:
        return longest_palindrome_iter(text)

    for fn in (cold, iterative):
        times = repeat(fn, number=10, repeat=5)
        print(fn.__name__, f"{median(times) * 100:.3f} ms")


def main() -> None:
    print("Recursion limit:", sys.getrecursionlimit())
    print("Quicksort:", quicksort([4, 1, 4, -2, 3]))
    tree = Node(4, Node(2, Node(1), Node(3)), Node(6, None, Node(7)))
    for walk in (preorder, inorder, postorder):
        print(walk.__name__, list(walk(tree)))
    print("BFS:", bfs_level_order(tree))
    print("DFS:", dfs_preorder_iter(tree))
    fib.cache_clear()
    print("F(30):", fib(30), fib_iter(30))
    print(fib.cache_info())
    palindrome_range.cache_clear()
    for text in ("потоп", "абба", "хтуту", "а🙂а"):
        print(text, is_palindrome(text), longest_palindrome(text))
    print(palindrome_range.cache_info())
    palindrome_range.cache_clear()
    print(palindrome_range.cache_info())
    benchmark()


if __name__ == "__main__":
    main()
