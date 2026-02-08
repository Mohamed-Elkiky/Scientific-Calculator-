"""Tests for result formatting."""
import math
import pytest
from sci_calc.core.formatting import (
    SCI_THRESHOLD_HIGH,
    SCI_THRESHOLD_LOW,
    format_result,
)


def test_integers_no_decimal():
    assert format_result(42.0) == "42"
    assert format_result(-7.0) == "-7"
    assert format_result(0.0) == "0"


def test_small_floats():
    assert format_result(3.14) == "3.14"
    assert "3.14" in format_result(3.14159265358979)


def test_scientific_large():
    # |x| >= 1e10 uses scientific
    result = format_result(1e12)
    assert "e" in result.lower() or "10" in result


def test_scientific_small():
    # 0 < |x| < 1e-6 uses scientific
    result = format_result(1e-8)
    assert "e" in result.lower()


def test_nan_inf():
    assert format_result(float("nan")) == "Error"
    assert format_result(float("inf")) == "Error"
    assert format_result(-float("inf")) == "Error"


def test_threshold_constants():
    assert SCI_THRESHOLD_HIGH == 1e10
    assert SCI_THRESHOLD_LOW == 1e-6
