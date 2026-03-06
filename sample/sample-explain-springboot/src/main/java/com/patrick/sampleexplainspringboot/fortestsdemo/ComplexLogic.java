package com.patrick.sampleexplainspringboot.fortestsdemo;

import java.util.List;

public class ComplexLogic {

    public int deeplyNestedProcessor(int a, int b, int c, int d, int e) {
        int score = 0;

        if (a > 0) {
            if (b > 0) {
                if (c > 0) {
                    if (d > 0) {
                        if (e > 0) {
                            score += 10;
                        } else {
                            score += 9;
                        }
                    } else if (d == 0) {
                        if (e % 2 == 0) {
                            score += 8;
                        } else {
                            score += 7;
                        }
                    } else {
                        score += 6;
                    }
                } else if (c == 0) {
                    if (d > 10) {
                        score += 5;
                    } else if (d > 5) {
                        score += 4;
                    } else {
                        score += 3;
                    }
                } else {
                    score += 2;
                }
            } else if (b == 0) {
                if (a > 10 && c > 10) {
                    score += 11;
                } else if (a > 10 || c > 10) {
                    score += 12;
                } else {
                    score += 13;
                }
            } else {
                score += 14;
            }
        } else if (a == 0) {
            if (b < 0 && c < 0) {
                score += 15;
            } else if (b < 0 || c < 0) {
                score += 16;
            } else {
                score += 17;
            }
        } else {
            if (a < -10) {
                score += 18;
            } else {
                score += 19;
            }
        }

        return score;
    }

    public String stateMachine(String state, List<String> events) {
        String current = state;
        for (String event : events) {
            switch (current) {
                case "INIT":
                    if ("start".equals(event)) {
                        current = "RUNNING";
                    } else if ("pause".equals(event)) {
                        current = "INIT";
                    } else {
                        current = "ERROR";
                    }
                    break;
                case "RUNNING":
                    if ("pause".equals(event)) {
                        current = "PAUSED";
                    } else if ("stop".equals(event)) {
                        current = "STOPPED";
                    } else if ("tick".equals(event)) {
                        current = "RUNNING";
                    } else {
                        current = "ERROR";
                    }
                    break;
                case "PAUSED":
                    if ("resume".equals(event)) {
                        current = "RUNNING";
                    } else if ("stop".equals(event)) {
                        current = "STOPPED";
                    } else {
                        current = "PAUSED";
                    }
                    break;
                case "STOPPED":
                    if ("reset".equals(event)) {
                        current = "INIT";
                    } else {
                        current = "STOPPED";
                    }
                    break;
                default:
                    if ("reset".equals(event)) {
                        current = "INIT";
                    } else {
                        current = "ERROR";
                    }
                    break;
            }
        }
        return current;
    }

    public int anotherComplexFunction(int x, int y, String mode) {
        int result = 0;
        if ("A".equals(mode)) {
            if (x > y) {
                result = x - y;
            } else if (x == y) {
                result = x + y;
            } else {
                result = y - x;
            }
        } else if ("B".equals(mode)) {
            if (x > 0 && y > 0) {
                result = x * y;
            } else if (x < 0 && y < 0) {
                result = x + y;
            } else {
                result = x - y;
            }
        } else if ("C".equals(mode)) {
            if (x == 0 || y == 0) {
                result = 0;
            } else if (x % y == 0) {
                result = x / y;
            } else {
                result = x % y;
            }
        } else {
            if (x > 100 || y > 100) {
                result = 100;
            } else if (x < -100 || y < -100) {
                result = -100;
            } else {
                result = x + y;
            }
        }
        return result;
    }
}
