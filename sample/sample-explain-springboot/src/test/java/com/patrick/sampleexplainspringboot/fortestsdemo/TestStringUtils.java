package com.patrick.sampleexplainspringboot.fortestsdemo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import org.junit.jupiter.api.Test;

class TestStringUtils {

    private final StringUtils stringUtils = new StringUtils();

    @Test
    void countVowels_null_shouldReturnZero() {
        assertEquals(0, stringUtils.countVowels(null));
    }

    @Test
    void countVowels_empty_shouldReturnZero() {
        assertEquals(0, stringUtils.countVowels(""));
    }

    @Test
    void countVowels_hello_shouldReturnTwo() {
        assertEquals(2, stringUtils.countVowels("hello"));
    }

    @Test
    void countVowels_allVowels_shouldReturnFive() {
        assertEquals(5, stringUtils.countVowels("aeiou"));
    }

    @Test
    void truncate_shortText_shouldRemainSame() {
        assertEquals("cat", stringUtils.truncate("cat", 5));
    }

    @Test
    void truncate_exactLength_shouldRemainSame() {
        assertEquals("hello", stringUtils.truncate("hello", 5));
    }

    @Test
    void truncate_longText_shouldAddEllipsis() {
        assertEquals("he...", stringUtils.truncate("hello world", 5));
    }

    @Test
    void truncate_whenMaxLessThanThree_shouldHandleBoundary() {
        assertEquals("..", stringUtils.truncate("hello", 2));
    }

    @Test
    void buggyJoin_strings_shouldWork() {
        assertEquals("a,b,c", stringUtils.buggyJoin(List.of("a", "b", "c"), ","));
    }

    @Test
    void buggyJoin_numbers_shouldConvertToString() {
        assertEquals("1,2", stringUtils.buggyJoin(List.of(1, 2), ","));
    }

    @Test
    void buggyJoin_mixedTypes_shouldConvertAll() {
        assertEquals("a-2", stringUtils.buggyJoin(List.of("a", 2), "-"));
    }

    @Test
    void isPalindrome_shouldWork() {
        assertTrue(stringUtils.isPalindrome("Never odd or even"));
        assertFalse(stringUtils.isPalindrome("hello"));
    }
}
