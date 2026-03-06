package com.patrick.sampleexplainspringboot.fortestsdemo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.junit.jupiter.api.Test;

class TestComplexLogic {

    private final ComplexLogic logic = new ComplexLogic();

    @Test
    void deeplyNested_case1() {
        assertEquals(10, logic.deeplyNestedProcessor(1, 1, 1, 1, 1));
    }

    @Test
    void deeplyNested_case2() {
        assertEquals(9, logic.deeplyNestedProcessor(1, 1, 1, 1, 0));
    }

    @Test
    void deeplyNested_case3() {
        assertEquals(8, logic.deeplyNestedProcessor(1, 1, 1, 0, 2));
    }

    @Test
    void deeplyNested_case4() {
        assertEquals(7, logic.deeplyNestedProcessor(1, 1, 1, 0, 3));
    }

    @Test
    void deeplyNested_case5() {
        assertEquals(6, logic.deeplyNestedProcessor(1, 1, 1, -1, 3));
    }

    @Test
    void deeplyNested_case6() {
        assertEquals(11, logic.deeplyNestedProcessor(11, 0, 11, 1, 1));
    }

    @Test
    void deeplyNested_case7() {
        assertEquals(15, logic.deeplyNestedProcessor(0, -1, -1, 1, 1));
    }

    @Test
    void deeplyNested_case8() {
        assertEquals(18, logic.deeplyNestedProcessor(-11, 1, 1, 1, 1));
    }

    @Test
    void stateMachine_initToRunning() {
        assertEquals("RUNNING", logic.stateMachine("INIT", List.of("start")));
    }

    @Test
    void stateMachine_pauseFlow() {
        assertEquals("PAUSED", logic.stateMachine("INIT", List.of("start", "pause")));
    }

    @Test
    void stateMachine_stopFlow() {
        assertEquals("STOPPED", logic.stateMachine("RUNNING", List.of("stop")));
    }

    @Test
    void stateMachine_resumeFlow() {
        assertEquals("RUNNING", logic.stateMachine("PAUSED", List.of("resume")));
    }

    @Test
    void stateMachine_resetFlow() {
        assertEquals("INIT", logic.stateMachine("STOPPED", List.of("reset")));
    }

    @Test
    void stateMachine_invalidEvent() {
        assertEquals("ERROR", logic.stateMachine("INIT", List.of("boom")));
    }

    @Test
    void anotherComplex_modeA() {
        assertEquals(2, logic.anotherComplexFunction(5, 3, "A"));
    }

    @Test
    void anotherComplex_modeB() {
        assertEquals(15, logic.anotherComplexFunction(3, 5, "B"));
    }

    @Test
    void anotherComplex_modeC_divisible() {
        assertEquals(3, logic.anotherComplexFunction(9, 3, "C"));
    }

    @Test
    void anotherComplex_modeC_modulo() {
        assertEquals(1, logic.anotherComplexFunction(10, 3, "C"));
    }

    @Test
    void anotherComplex_defaultHigh() {
        assertEquals(100, logic.anotherComplexFunction(200, 3, "X"));
    }

    @Test
    void anotherComplex_defaultNormal() {
        assertEquals(8, logic.anotherComplexFunction(3, 5, "X"));
    }
}
