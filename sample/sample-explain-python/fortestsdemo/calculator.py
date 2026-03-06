"""
Calculator module — contains functions with varying quality.

Some functions are correct, some have bugs, and some have lint issues.
This module tests the correctness and quality scoring dimensions.
"""

import os  # noqa: F401 — unused import (ruff will flag this)
import sys  # noqa: F401 — unused import (ruff will flag this)
import json  # noqa: F401 — unused import (ruff will flag this)


def add(a, b):
    """Add two numbers. This function is correct."""
    return a + b


def subtract(a, b):
    """Subtract b from a. This function is correct."""
    return a - b


def multiply(a, b):
    """Multiply two numbers. This function is correct."""
    return a * b


def divide(a, b):
    """Divide a by b. BUG: No zero-division check."""
    return a / b


def safe_divide(a, b):
    """Divide a by b with zero-division protection."""
    if b == 0:
        return None
    return a / b


def buggy_average(numbers):
    """Calculate the average of a list. BUG: off-by-one error."""
    if not numbers:
        return 0
    total = sum(numbers)
    return total / (len(numbers) + 1)  # Bug: +1 causes wrong result


def incorrect_factorial(n):
    """Calculate factorial. BUG: wrong base case."""
    if n == 0:
        return 0  # Bug: factorial(0) should be 1, not 0
    return n * incorrect_factorial(n - 1)


def correct_factorial(n):
    """Calculate factorial correctly."""
    if n <= 1:
        return 1
    return n * correct_factorial(n - 1)


# --- Lint issues ---

x=1  # E251: missing whitespace around operator
y =  2  # E222: multiple spaces after operator
z = [1 , 2 , 3]  # E231: missing whitespace after comma


def unused_variable_function():
    """Function with unused variables."""
    result = 42  # F841: local variable 'result' is assigned but never used
    another = "hello"  # F841: unused variable
    return None


def bad_comparison_demo(x):
    """Demonstrate problematic patterns that trigger lint rules."""
    if x == None:  # E711: comparison to None
        return True
    if type(x) is int:  # E721: do not compare types, use isinstance()
        return x + 1
    return x
