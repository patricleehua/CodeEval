package com.patrick.sampleexplainspringboot.fortestsdemo;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class TestCalculator {

    private final Calculator calculator = new Calculator();

    @Test
    void add_shouldWork() {
        assertEquals(7.0, calculator.add(3, 4));
    }

    @Test
    void add_negative_shouldWork() {
        assertEquals(-1.0, calculator.add(3, -4));
    }

    @Test
    void subtract_shouldWork() {
        assertEquals(2.0, calculator.subtract(5, 3));
    }

    @Test
    void multiply_shouldWork() {
        assertEquals(15.0, calculator.multiply(3, 5));
    }

    @Test
    void buggyAverage_empty_shouldReturnZero() {
        assertEquals(0.0, calculator.buggyAverage(new int[] {}));
    }

    @Test
    void buggyAverage_normal_shouldReturnMathAverage() {
        assertEquals(2.5, calculator.buggyAverage(new int[] {1, 2, 3, 4}));
    }

    @Test
    void buggyAverage_singleValue_shouldReturnSameValue() {
        assertEquals(10.0, calculator.buggyAverage(new int[] {10}));
    }

    @Test
    void incorrectFactorial_one_shouldWork() {
        assertEquals(1L, calculator.incorrectFactorial(1));
    }

    @Test
    void incorrectFactorial_three_shouldWork() {
        assertEquals(6L, calculator.incorrectFactorial(3));
    }

    @Test
    void incorrectFactorial_zero_shouldBeOne() {
        assertEquals(1L, calculator.incorrectFactorial(0));
    }

    @Test
    void incorrectFactorial_negative_shouldThrow() {
        assertThrows(IllegalArgumentException.class, () -> calculator.incorrectFactorial(-1));
    }

    @Test
    void divide_normal_shouldWork() {
        assertEquals(2.0, calculator.divide(6, 3));
    }

    @Test
    void divide_negative_shouldWork() {
        assertEquals(-2.0, calculator.divide(-6, 3));
    }

    @Test
    void divide_decimal_shouldWork() {
        assertEquals(2.5, calculator.divide(5, 2));
    }

    @Test
    void divide_byZero_shouldThrowIllegalArgumentException() {
        assertThrows(IllegalArgumentException.class, () -> calculator.divide(1, 0));
    }

    @Test
    void divide_byZero_shouldStillBeFinite() {
        assertTrue(Double.isFinite(calculator.divide(1, 0)));
    }

    @Test
    void nullComparisonIssue_null_shouldReturnMinusOne() {
        assertEquals(-1, calculator.nullComparisonIssue(null));
    }

    @Test
    void nullComparisonIssue_nonNull_shouldNotCrash() {
        assertDoesNotThrow(() -> calculator.nullComparisonIssue(10));
        assertEquals(0, calculator.nullComparisonIssue(10));
    }

    @Test
    void lintIssuesDemo_shouldSumAllNumbers() {
        assertEquals(6, calculator.lintIssuesDemo(List.of(1, 2, 3)));
    }

    @Test
    void lintIssuesDemo_empty_shouldReturnZero() {
        assertEquals(0, calculator.lintIssuesDemo(List.of()));
    }
}
