"""Tests for the complex_logic module.

Tests the state machine and processor functions.
"""

from fortestsdemo.complex_logic import (
    deeply_nested_processor,
    another_complex_function,
    state_machine,
)


class TestDeeplyNestedProcessor:
    def test_parse_mode_basic(self):
        data = [{"key": "hello", "value": "world"}]
        result = deeply_nested_processor(data, "parse", None, None)
        assert result == ["hello=world"]

    def test_parse_mode_underscore(self):
        data = [{"key": "_private"}]
        result = deeply_nested_processor(data, "parse", None, None)
        assert result == ["private"]

    def test_empty_data(self):
        result = deeply_nested_processor([], "parse", None, None)
        assert result == []

    def test_empty_data_strict(self):
        try:
            deeply_nested_processor(None, "parse", None, None, strict=True)
            assert False, "Should have raised ValueError"
        except ValueError:
            pass

    def test_filter_mode(self):
        data = [1, 5, 10, 15, 20]
        options = {"min": 5, "max": 15}
        result = deeply_nested_processor(data, "filter", None, options)
        assert result == [5, 10, 15]

    def test_transform_upper(self):
        data = ["hello", "world"]
        result = deeply_nested_processor(data, "transform", ["upper"], None)
        assert result == ["HELLO", "WORLD"]


class TestAnotherComplexFunction:
    def test_basic_categorization(self):
        items = [
            {"category": "A", "priority": "high", "value": 200},
            {"category": "A", "priority": "high", "value": 50},
            {"category": "B", "value": 10, "priority": "normal"},
        ]
        result = another_complex_function({}, items)
        assert "A_high_big" in result
        assert "A_high_small" in result
        assert "B_active" in result


class TestStateMachine:
    def test_basic_flow(self):
        result = state_machine(["START", "DATA", "DATA", "STOP"])
        assert result["final_state"] == "STOPPED"
        assert "started" in result["output"]
        assert "stopped" in result["output"]
        assert result["output"].count("processed") == 2

    def test_error_and_retry(self):
        result = state_machine(["START", "ERROR", "RETRY", "DATA", "STOP"])
        assert result["final_state"] == "STOPPED"
        assert result["errors"] == 1

    def test_pause_resume(self):
        result = state_machine(["START", "PAUSE", "RESUME", "STOP"])
        assert result["final_state"] == "STOPPED"
        assert "paused" in result["output"]
        assert "resumed" in result["output"]

    def test_unrecognized_initial_token(self):
        result = state_machine(["UNKNOWN"])
        assert result["final_state"] == "INIT"
        assert "ignored(UNKNOWN)" in result["output"]
