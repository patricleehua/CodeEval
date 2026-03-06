"""Tests for the calculator module.

Contains a mix of passing and failing tests to validate
the correctness scoring dimension of code-eval.
"""

import pytest
from fortestsdemo.calculator import (
    add,
    subtract,
    multiply,
    divide,
    safe_divide,
    buggy_average,
    incorrect_factorial,
    correct_factorial,
    unused_variable_function,
)


# --- Passing tests ---

class TestAdd:
    def test_positive_numbers(self):
        assert add(2, 3) == 5

    def test_negative_numbers(self):
        assert add(-1, -2) == -3

    def test_zero(self):
        assert add(0, 0) == 0

    def test_mixed(self):
        assert add(-1, 3) == 2


class TestSubtract:
    def test_basic(self):
        assert subtract(5, 3) == 2

    def test_negative_result(self):
        assert subtract(3, 5) == -2


class TestMultiply:
    def test_basic(self):
        assert multiply(3, 4) == 12

    def test_zero(self):
        assert multiply(5, 0) == 0


class TestSafeDivide:
    def test_basic(self):
        assert safe_divide(10, 2) == 5.0

    def test_zero_division(self):
        assert safe_divide(10, 0) is None


class TestCorrectFactorial:
    def test_zero(self):
        assert correct_factorial(0) == 1

    def test_five(self):
        assert correct_factorial(5) == 120


# --- Failing tests (testing buggy functions) ---

class TestDivide:
    def test_basic(self):
        assert divide(10, 2) == 5.0

    def test_zero_division_should_fail(self):
        """This test will FAIL because divide doesn't handle zero division."""
        with pytest.raises(ValueError):
            divide(10, 0)  # Will raise ZeroDivisionError, not ValueError


class TestBuggyAverage:
    def test_average_basic(self):
        """This test will FAIL due to off-by-one bug."""
        assert buggy_average([10, 20, 30]) == 20.0  # Returns 15.0 due to +1

    def test_average_single(self):
        """This test will FAIL due to off-by-one bug."""
        assert buggy_average([42]) == 42.0  # Returns 21.0 due to +1

    def test_empty_list(self):
        """This test passes."""
        assert buggy_average([]) == 0


class TestIncorrectFactorial:
    def test_zero_factorial(self):
        """This test will FAIL because factorial(0) returns 0 instead of 1."""
        assert incorrect_factorial(0) == 1  # Returns 0

    def test_five_factorial(self):
        """This test will FAIL because incorrect base case cascades."""
        assert incorrect_factorial(5) == 120  # Returns 0 (because f(0)=0)


class TestUnusedVariableFunction:
    def test_returns_none(self):
        assert unused_variable_function() is None
