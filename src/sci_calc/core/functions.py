"""Math function implementations with domain checks and DEG/RAD support."""
from __future__ import annotations

import math

ALLOWED_NAMES = {"pi": math.pi, "e": math.e}
ALLOWED_CALLS = {
    "sin", "cos", "tan", "asin", "acos", "atan",
    "ln", "log10", "sqrt", "abs", "factorial", "recip",
}


def apply_math_function(name: str, arg: float, deg_mode: bool) -> float:
    """Apply a single-argument math function with domain checks and DEG/RAD."""
    if name == "sin":
        x = math.radians(arg) if deg_mode else arg
        return math.sin(x)
    if name == "cos":
        x = math.radians(arg) if deg_mode else arg
        return math.cos(x)
    if name == "tan":
        x = math.radians(arg) if deg_mode else arg
        return math.tan(x)
    if name == "asin":
        r = math.asin(arg)
        return math.degrees(r) if deg_mode else r
    if name == "acos":
        r = math.acos(arg)
        return math.degrees(r) if deg_mode else r
    if name == "atan":
        r = math.atan(arg)
        return math.degrees(r) if deg_mode else r
    if name == "ln":
        if arg <= 0:
            raise ValueError("Domain error: ln of non-positive")
        return math.log(arg)
    if name == "log10":
        if arg <= 0:
            raise ValueError("Domain error: log10 of non-positive")
        return math.log10(arg)
    if name == "sqrt":
        if arg < 0:
            raise ValueError("Domain error: sqrt of negative")
        return math.sqrt(arg)
    if name == "abs":
        return abs(arg)
    if name == "factorial":
        if arg != int(arg) or arg < 0:
            raise ValueError("Factorial: non-negative integer only")
        try:
            return float(math.factorial(int(arg)))
        except (ValueError, OverflowError):
            raise ValueError("Factorial: domain or overflow")
    if name == "recip":
        if arg == 0:
            raise ValueError("Division by zero")
        return 1.0 / arg
    raise ValueError(f"Unsupported function: {name}")
