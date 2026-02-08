"""Result formatting with scientific notation thresholds."""
from __future__ import annotations

import math

SCI_THRESHOLD_HIGH = 1e10
SCI_THRESHOLD_LOW = 1e-6
SIG_DIGITS = 12


def format_result(x: float) -> str:
    """Format result: no .0 for integers; scientific for very large/small; trim noise."""
    if math.isnan(x) or math.isinf(x):
        return "Error"
    if x == 0:
        return "0"
    abs_x = abs(x)
    if abs_x >= SCI_THRESHOLD_HIGH or (0 < abs_x < SCI_THRESHOLD_LOW):
        s = f"{x:.6e}"
        if "e" in s:
            base, exp = s.split("e")
            base = base.rstrip("0").rstrip(".")
            exp_int = int(exp)
            return f"{base}e{exp_int}" if exp_int != 0 else base
        return s
    if abs_x >= 1:
        x_rounded = round(x, max(0, SIG_DIGITS - len(str(int(abs_x)))))
    else:
        x_rounded = round(x, SIG_DIGITS)
    if x_rounded == int(x_rounded):
        return str(int(x_rounded))
    return f"{x_rounded:.10g}".rstrip("0").rstrip(".")
