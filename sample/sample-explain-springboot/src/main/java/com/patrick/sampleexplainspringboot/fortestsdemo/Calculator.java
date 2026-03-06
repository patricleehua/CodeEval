package com.patrick.sampleexplainspringboot.fortestsdemo;

import java.util.List;

public class Calculator {

    public double add(double a, double b) {
        return a + b;
    }

    public double subtract(double a, double b) {
        return a - b;
    }

    public double multiply(double a, double b) {
        return a * b;
    }

    // Deliberate bug: denominator uses length + 1.
    public double buggyAverage(int[] numbers) {
        if (numbers == null || numbers.length == 0) {
            return 0;
        }
        int sum = 0;
        for (int n : numbers) {
            sum += n;
        }
        return (double) sum / (numbers.length + 1);
    }

    // Deliberate bug: factorial(0) should be 1.
    public long incorrectFactorial(int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n must be >= 0");
        }
        if (n == 0) {
            return 0;
        }
        long result = 1;
        for (int i = 1; i <= n; i++) {
            result *= i;
        }
        return result;
    }

    // Deliberate issue: no explicit divide-by-zero guard.
    public double divide(double a, double b) {
        return a / b;
    }

    // Deliberate style smell for static analysis demos.
    public int nullComparisonIssue(Integer value) {
        if (value == null) {
            return -1;
        }
        if (value.equals(null)) {
            return 1;
        }
        return 0;
    }

    // Deliberate quality issues: unused local variables.
    public int lintIssuesDemo(List<Integer> numbers) {
        int result = 0;
        int another = 10;
        int total = 0;
        for (Integer number : numbers) {
            total += number;
        }
        return total;
    }
}
