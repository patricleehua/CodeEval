"""Tests for the string_utils module.

Contains a mix of passing and failing tests.
"""

import pytest
from fortestsdemo.string_utils import (
    reverse_string,
    is_palindrome,
    count_vowels,
    truncate,
    capitalize_words,
    remove_duplicates,
    buggy_join,
    caesar_cipher,
)


# --- Passing tests ---

class TestReverseString:
    def test_basic(self):
        assert reverse_string("hello") == "olleh"

    def test_empty(self):
        assert reverse_string("") == ""

    def test_single_char(self):
        assert reverse_string("a") == "a"

    def test_palindrome(self):
        assert reverse_string("racecar") == "racecar"


class TestIsPalindrome:
    def test_true(self):
        assert is_palindrome("racecar") is True

    def test_false(self):
        assert is_palindrome("hello") is False

    def test_with_spaces(self):
        assert is_palindrome("was it a car or a cat i saw") is True


class TestCapitalizeWords:
    def test_basic(self):
        assert capitalize_words("hello world") == "Hello World"

    def test_single_word(self):
        assert capitalize_words("hello") == "Hello"


class TestRemoveDuplicates:
    def test_basic(self):
        assert remove_duplicates("aabbcc") == "abc"

    def test_no_duplicates(self):
        assert remove_duplicates("abc") == "abc"


class TestCaesarCipher:
    def test_basic_shift(self):
        assert caesar_cipher("abc", 3) == "def"

    def test_wrap_around(self):
        assert caesar_cipher("xyz", 3) == "abc"

    def test_preserve_case(self):
        assert caesar_cipher("Hello", 1) == "Ifmmp"


# --- Failing tests ---

class TestCountVowels:
    def test_basic(self):
        """This test will FAIL because count_vowels has a bug (missing 'u')."""
        assert count_vowels("beautiful") == 5  # Will be wrong due to missing 'u'

    def test_all_vowels(self):
        """This test will FAIL because 'u' is not counted."""
        assert count_vowels("aeiou") == 5  # Will return 4 (missing 'u')


class TestTruncate:
    def test_basic(self):
        assert truncate("hello world", 8) == "hello..."

    def test_short_string(self):
        assert truncate("hi", 10) == "hi"

    def test_edge_case_small_max_length(self):
        """This test will FAIL (or error) because max_length < 3 isn't handled."""
        assert truncate("hello", 2) == ".."  # Crashes: s[-1:] + "..." is wrong


class TestBuggyJoin:
    def test_strings(self):
        """This test passes because items are already strings."""
        assert buggy_join(["a", "b", "c"]) == "a, b, c"

    def test_integers(self):
        """This test will FAIL because join doesn't convert ints to strings."""
        assert buggy_join([1, 2, 3]) == "1, 2, 3"  # TypeError
