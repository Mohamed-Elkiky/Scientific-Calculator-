"""Tests for the safe AST evaluator."""
import math
import pytest
from sci_calc.core.evaluator import safe_eval


def test_basic_operations():
    assert safe_eval("1 + 2", True) == 3.0
    assert safe_eval("10 - 3", True) == 7.0
    assert safe_eval("4 * 5", True) == 20.0
    assert safe_eval("20 / 4", True) == 5.0


def test_parentheses():
    assert safe_eval("(1 + 2) * 3", True) == 9.0
    assert safe_eval("2 * (3 + 4)", True) == 14.0


def test_power():
    assert safe_eval("2 ** 10", True) == 1024.0
    assert safe_eval("3 ** 2", True) == 9.0


def test_division_by_zero():
    with pytest.raises(ValueError, match="Division by zero"):
        safe_eval("1 / 0", True)


def test_invalid_expression():
    with pytest.raises(ValueError, match="Invalid expression"):
        safe_eval("1 + ", True)
    with pytest.raises(ValueError, match="Invalid expression"):
        safe_eval("", True)


def test_unknown_name_blocked():
    with pytest.raises(ValueError, match="Unknown name"):
        safe_eval("os.system('x')", True)
    with pytest.raises(ValueError, match="Unknown name"):
        safe_eval("__import__('os')", True)


def test_constants():
    assert abs(safe_eval("pi", True) - math.pi) < 1e-10
    assert abs(safe_eval("e", True) - math.e) < 1e-10


def test_normalized_operators():
    assert safe_eval("3 × 4", True) == 12.0
    assert safe_eval("20 ÷ 4", True) == 5.0
    assert safe_eval("2 ^ 3", True) == 8.0
