from itertools import product

from algorithms import (
    is_palindrome,
    is_palindrome_iter,
    longest_palindrome,
    longest_palindrome_iter,
    palindrome_range,
)


def test_empty_and_single() -> None:
    for text in ("", "я"):
        assert is_palindrome(text)
        assert longest_palindrome(text) == text


def test_unicode() -> None:
    for text in ("потоп", "дід", "а🙂а", "上海自来水来自海上"):
        assert is_palindrome(text)
        assert is_palindrome_iter(text)
        assert longest_palindrome(text) == text


def test_not_palindrome() -> None:
    assert not is_palindrome("Козак")
    assert not is_palindrome("Аа")


def test_even_odd() -> None:
    assert longest_palindrome("хаббау") == "абба"
    assert longest_palindrome("хтуту") == "тут"


def test_leftmost_tie() -> None:
    assert longest_palindrome("абавгв") == "аба"
    assert longest_palindrome("abc") == "a"


def test_cache() -> None:
    palindrome_range.cache_clear()
    assert is_palindrome("око")
    assert is_palindrome("око")
    assert palindrome_range.cache_info().hits == 1
    assert not is_palindrome("оса")
    palindrome_range.cache_clear()
    assert palindrome_range.cache_info().currsize == 0


def test_all_short_strings() -> None:
    for size in range(8):
        for symbols in product("аб", repeat=size):
            text = "".join(symbols)
            assert is_palindrome(text) == (text == text[::-1])
            assert longest_palindrome(text) == longest_palindrome_iter(text)


def test_deep_input() -> None:
    assert is_palindrome_iter("ї" * 10000)
