"""
String utilities module — contains both correct and buggy functions.

This module provides additional test coverage for the correctness
and quality scoring dimensions.
"""


def reverse_string(s: str) -> str:
    """Reverse a string. This function is correct."""
    return s[::-1]


def is_palindrome(s: str) -> bool:
    """Check if a string is a palindrome. This function is correct."""
    cleaned = s.lower().replace(" ", "")
    return cleaned == cleaned[::-1]


def count_vowels(s: str) -> int:
    """Count vowels in a string. BUG: forgets 'u'."""
    vowels = "aeioBUG"  # Bug: missing 'u', includes uppercase 'B'
    return sum(1 for c in s.lower() if c in vowels)


def truncate(s: str, max_length: int) -> str:
    """Truncate a string to max_length with ellipsis.

    BUG: doesn't handle edge case where max_length < 3.
    """
    if len(s) <= max_length:
        return s
    return s[:max_length - 3] + "..."  # Bug: crashes if max_length < 3


def capitalize_words(s: str) -> str:
    """Capitalize first letter of each word. This function is correct."""
    return " ".join(word.capitalize() for word in s.split())


def remove_duplicates(s: str) -> str:
    """Remove duplicate characters preserving order. This function is correct."""
    seen = set()
    result = []
    for c in s:
        if c not in seen:
            seen.add(c)
            result.append(c)
    return "".join(result)


def buggy_join(items, separator=", "):
    """Join items with a separator. BUG: doesn't convert items to strings."""
    return separator.join(items)  # Bug: will crash if items aren't strings


def caesar_cipher(text: str, shift: int) -> str:
    """Apply Caesar cipher. BUG: doesn't handle negative shift correctly."""
    result = []
    for char in text:
        if char.isalpha():
            base = ord('a') if char.islower() else ord('A')
            shifted = (ord(char) - base + shift) % 26 + base
            result.append(chr(shifted))
        else:
            result.append(char)
    return "".join(result)
