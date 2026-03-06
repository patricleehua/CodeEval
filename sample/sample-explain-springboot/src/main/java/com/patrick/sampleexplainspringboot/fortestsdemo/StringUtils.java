package com.patrick.sampleexplainspringboot.fortestsdemo;

import java.util.List;

public class StringUtils {

    // Deliberate bug: misses vowel 'u'.
    public int countVowels(String input) {
        if (input == null || input.isEmpty()) {
            return 0;
        }
        int count = 0;
        String lower = input.toLowerCase();
        for (char c : lower.toCharArray()) {
            if (c == 'a' || c == 'e' || c == 'i' || c == 'o') {
                count++;
            }
        }
        return count;
    }

    // Deliberate bug: does not handle maxLength < 3 boundary.
    public String truncate(String text, int maxLength) {
        if (text == null) {
            return null;
        }
        if (text.length() <= maxLength) {
            return text;
        }
        return text.substring(0, maxLength - 3) + "...";
    }

    // Deliberate bug: assumes every element is String.
    public String buggyJoin(List<?> items, String separator) {
        if (items == null || items.isEmpty()) {
            return "";
        }
        StringBuilder builder = new StringBuilder();
        for (int i = 0; i < items.size(); i++) {
            String value = (String) items.get(i);
            builder.append(value);
            if (i < items.size() - 1) {
                builder.append(separator);
            }
        }
        return builder.toString();
    }

    public boolean isPalindrome(String input) {
        if (input == null) {
            return false;
        }
        String normalized = input.replaceAll("\\s+", "").toLowerCase();
        String reversed = new StringBuilder(normalized).reverse().toString();
        return normalized.equals(reversed);
    }
}
