"""Tests for DEG/RAD trig and math functions."""
import math
import pytest
from sci_calc.core.functions import apply_math_function


def test_sin_deg():
    # sin(30°) = 0.5
    result = apply_math_function("sin", 30.0, deg_mode=True)
    assert abs(result - 0.5) < 1e-10


def test_sin_rad():
    result = apply_math_function("sin", math.pi / 2, deg_mode=False)
    assert abs(result - 1.0) < 1e-10


def test_cos_deg():
    assert abs(apply_math_function("cos", 60.0, deg_mode=True) - 0.5) < 1e-10


def test_tan_deg():
    assert abs(apply_math_function("tan", 45.0, deg_mode=True) - 1.0) < 1e-6


def test_asin_returns_deg():
    # asin(0.5) in deg mode returns 30
    result = apply_math_function("asin", 0.5, deg_mode=True)
    assert abs(result - 30.0) < 1e-6


def test_asin_returns_rad():
    result = apply_math_function("asin", 0.5, deg_mode=False)
    assert abs(result - math.pi / 6) < 1e-10


def test_ln_domain():
    assert abs(apply_math_function("ln", math.e, True) - 1.0) < 1e-10
    with pytest.raises(ValueError, match="ln of non-positive"):
        apply_math_function("ln", -1, True)


def test_sqrt_domain():
    assert apply_math_function("sqrt", 4.0, True) == 2.0
    with pytest.raises(ValueError, match="sqrt of negative"):
        apply_math_function("sqrt", -1, True)


def test_factorial():
    assert apply_math_function("factorial", 5.0, True) == 120.0
    with pytest.raises(ValueError, match="non-negative integer"):
        apply_math_function("factorial", -1, True)
    with pytest.raises(ValueError, match="non-negative integer"):
        apply_math_function("factorial", 2.5, True)


def test_recip():
    assert apply_math_function("recip", 4.0, True) == 0.25
    with pytest.raises(ValueError, match="Division by zero"):
        apply_math_function("recip", 0.0, True)
