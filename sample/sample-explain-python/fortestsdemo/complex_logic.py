"""
Complex module — contains functions with high cyclomatic complexity.

This module tests the maintainability scoring dimension (radon scanner).
Functions are intentionally written with deep nesting and many branches
to produce high cyclomatic complexity scores.
"""


def deeply_nested_processor(data, mode, flags, options, strict=False):
    """A function with extremely high cyclomatic complexity (CC > 20).

    This function intentionally has many branches, nested conditions,
    and loops to trigger high cyclomatic complexity scores.
    """
    result = []

    if not data:
        if strict:
            raise ValueError("Data is required in strict mode")
        else:
            return []

    if mode == "parse":
        for item in data:
            if isinstance(item, dict):
                if "key" in item:
                    if item["key"] is not None:
                        if isinstance(item["key"], str):
                            if item["key"].startswith("_"):
                                if strict:
                                    continue
                                else:
                                    result.append(item["key"][1:])
                            elif item["key"].startswith("#"):
                                result.append(item["key"])
                            else:
                                if "value" in item:
                                    if item["value"] is not None:
                                        result.append(f"{item['key']}={item['value']}")
                                    else:
                                        result.append(item["key"])
                                else:
                                    result.append(item["key"])
                        elif isinstance(item["key"], int):
                            if item["key"] > 0:
                                result.append(str(item["key"]))
                            elif item["key"] == 0:
                                if not strict:
                                    result.append("0")
                            else:
                                if flags and "allow_negative" in flags:
                                    result.append(str(item["key"]))
                    else:
                        if strict:
                            raise ValueError("Null key found")
                else:
                    if "name" in item:
                        result.append(item["name"])
                    elif "id" in item:
                        result.append(str(item["id"]))
            elif isinstance(item, str):
                if len(item) > 0:
                    if item[0].isupper():
                        result.append(item)
                    elif item[0].isdigit():
                        if strict:
                            continue
                        else:
                            result.append(item)
                    else:
                        result.append(item.capitalize())
            elif isinstance(item, (int, float)):
                if item > 0:
                    result.append(str(item))
                elif item == 0 and not strict:
                    result.append("0")
    elif mode == "filter":
        for item in data:
            if options and "min" in options:
                if isinstance(item, (int, float)):
                    if item >= options["min"]:
                        if "max" in options:
                            if item <= options["max"]:
                                result.append(item)
                        else:
                            result.append(item)
            elif options and "pattern" in options:
                if isinstance(item, str):
                    if options["pattern"] in item:
                        result.append(item)
            else:
                result.append(item)
    elif mode == "transform":
        for item in data:
            if isinstance(item, str):
                if flags and "upper" in flags:
                    result.append(item.upper())
                elif flags and "lower" in flags:
                    result.append(item.lower())
                else:
                    result.append(item)
            elif isinstance(item, (int, float)):
                if flags and "double" in flags:
                    result.append(item * 2)
                elif flags and "negate" in flags:
                    result.append(-item)
                else:
                    result.append(item)
            else:
                result.append(item)
    else:
        if strict:
            raise ValueError(f"Unknown mode: {mode}")
        else:
            result = list(data)

    return result


def another_complex_function(config, items, debug=False):
    """Another function with moderate-high complexity (CC ~15).

    Contains multiple conditional branches and loops.
    """
    output = {}

    for item in items:
        category = item.get("category", "unknown")
        value = item.get("value", 0)
        priority = item.get("priority", "normal")

        if category == "A":
            if priority == "high":
                if value > 100:
                    output.setdefault("A_high_big", []).append(value)
                else:
                    output.setdefault("A_high_small", []).append(value)
            elif priority == "low":
                output.setdefault("A_low", []).append(value)
            else:
                output.setdefault("A_normal", []).append(value)
        elif category == "B":
            if value > 0:
                if priority != "low":
                    output.setdefault("B_active", []).append(value)
                else:
                    output.setdefault("B_inactive", []).append(value)
            else:
                if debug:
                    print(f"Skipping zero-value B item: {item}")
        elif category == "C":
            if config.get("include_c", False):
                output.setdefault("C_all", []).append(value)
        else:
            if config.get("strict", False):
                raise ValueError(f"Unknown category: {category}")
            elif debug:
                print(f"Unknown category: {category}")

    # Post-processing
    if config.get("sort", False):
        for key in output:
            output[key].sort()

    if config.get("limit"):
        limit = config["limit"]
        for key in output:
            output[key] = output[key][:limit]

    return output


def state_machine(input_sequence):
    """A state machine implementation with many transitions (CC ~15)."""
    state = "INIT"
    output = []
    error_count = 0

    for token in input_sequence:
        if state == "INIT":
            if token == "START":
                state = "RUNNING"
                output.append("started")
            elif token == "RESET":
                state = "INIT"
            elif token == "ERROR":
                state = "ERROR"
                error_count += 1
            else:
                output.append(f"ignored({token})")
        elif state == "RUNNING":
            if token == "PAUSE":
                state = "PAUSED"
                output.append("paused")
            elif token == "STOP":
                state = "STOPPED"
                output.append("stopped")
            elif token == "ERROR":
                state = "ERROR"
                error_count += 1
                output.append("error")
            elif token == "DATA":
                output.append("processed")
            else:
                output.append(f"unknown({token})")
        elif state == "PAUSED":
            if token == "RESUME":
                state = "RUNNING"
                output.append("resumed")
            elif token == "STOP":
                state = "STOPPED"
                output.append("stopped_from_pause")
            elif token == "ERROR":
                state = "ERROR"
                error_count += 1
            else:
                pass  # ignore in paused state
        elif state == "ERROR":
            if token == "RESET":
                state = "INIT"
                error_count = 0
                output.append("reset")
            elif token == "RETRY":
                state = "RUNNING"
                output.append("retried")
            else:
                error_count += 1
        elif state == "STOPPED":
            if token == "RESET":
                state = "INIT"
                output.append("reset")
            else:
                pass  # ignore in stopped state

    return {"output": output, "final_state": state, "errors": error_count}
