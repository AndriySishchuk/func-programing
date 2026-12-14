from __future__ import annotations

from collections import deque
from collections.abc import Iterator
from dataclasses import dataclass
from functools import cache, lru_cache
from random import Random


def quicksort(xs: list[int]) -> list[int]:
    rng = Random()

    def sort(values: list[int]) -> list[int]:
        if len(values) < 2:
            return values.copy()
        pivot = rng.choice(values)
        low = [x for x in values if x < pivot]
        same = [x for x in values if x == pivot]
        high = [x for x in values if x > pivot]
        return sort(low) + same + sort(high)

    return sort(xs)


@dataclass(frozen=True, slots=True)
class Node:
    key: int
    left: Node | None = None
    right: Node | None = None


def preorder(t: Node | None) -> Iterator[int]:
    if t is not None:
        yield t.key
        yield from preorder(t.left)
        yield from preorder(t.right)


def inorder(t: Node | None) -> Iterator[int]:
    if t is not None:
        yield from inorder(t.left)
        yield t.key
        yield from inorder(t.right)


def postorder(t: Node | None) -> Iterator[int]:
    if t is not None:
        yield from postorder(t.left)
        yield from postorder(t.right)
        yield t.key


def bfs_level_order(t: Node | None) -> list[int]:
    queue = deque([t] if t else [])
    result = []
    while queue:
        node = queue.popleft()
        result.append(node.key)
        if node.left:
            queue.append(node.left)
        if node.right:
            queue.append(node.right)
    return result


def dfs_preorder_iter(t: Node | None) -> list[int]:
    stack = [t] if t else []
    result = []
    while stack:
        node = stack.pop()
        result.append(node.key)
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return result


@cache
def fib(n: int) -> int:
    if n < 0:
        raise ValueError("Negative index")
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def fib_iter(n: int) -> int:
    if n < 0:
        raise ValueError("Negative index")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


@lru_cache(maxsize=65536)
def palindrome_range(text: str, left: int, right: int) -> bool:
    if left >= right:
        return True
    return text[left] == text[right] and palindrome_range(text, left + 1, right - 1)


def is_palindrome(text: str) -> bool:
    return palindrome_range(text, 0, len(text) - 1)


def is_palindrome_iter(text: str) -> bool:
    left, right = 0, len(text) - 1
    while left < right:
        if text[left] != text[right]:
            return False
        left += 1
        right -= 1
    return True


def longest_palindrome(text: str) -> str:
    """Return the leftmost longest contiguous palindrome."""

    @cache
    def best(left: int, right: int) -> tuple[int, int]:
        if left >= right or palindrome_range(text, left, right):
            return left, right - left + 1
        a = best(left, right - 1)
        b = best(left + 1, right)
        return a if a[1] >= b[1] else b

    start, size = best(0, len(text) - 1)
    return text[start : start + size]


def longest_palindrome_iter(text: str) -> str:
    start = size = 0
    for center in range(len(text)):
        for offset in (0, 1):
            left, right = center, center + offset
            while left >= 0 and right < len(text) and text[left] == text[right]:
                if right - left + 1 > size:
                    start, size = left, right - left + 1
                left -= 1
                right += 1
    return text[start : start + size]
