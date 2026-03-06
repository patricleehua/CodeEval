package com.example;

public class Risky {
    public void demo() {
        try {
            int x = 42;
        } catch (Exception e) {}

        String password = "secret123";
        String digest = java.security.MessageDigest.getInstance("MD5").toString();
        String url = "http://example.com/path"; // intentionally insecure
        String s = "This line is intentionally made very very very very very very very very very very very very very very long to trigger LONG_LINE";
        System.out.println(password + digest + url + s);
    }
}
