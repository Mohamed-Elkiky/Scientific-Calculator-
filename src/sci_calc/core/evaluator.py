"""Safe AST-based expression evaluator (no eval())."""
from __future__ import annotations

import ast
import math

from sci_calc.core.functions import ALLOWED_CALLS, ALLOWED_NAMES, apply_math_function


def safe_eval(expr: str, deg_mode: bool) -> float:
    """
    Safely evaluate a mathematical expression using ast with a strict whitelist.
    Only numeric literals, allowed names (pi, e), unary/binary ops, and whitelisted calls.
    """
    if not expr or not expr.strip():
        raise ValueError("Empty expression")
    expr = expr.strip().replace("×", "*").replace("÷", "/").replace("^", "**")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as e:
        raise ValueError(f"Invalid expression: {e.msg}")

    def _eval(node: ast.AST):
        if isinstance(node, ast.Constant):
            val = node.value
            if isinstance(val, (int, float)):
                return float(val)
            raise ValueError("Invalid constant")
        if isinstance(node, ast.Name):
            if node.id in ALLOWED_NAMES:
                return ALLOWED_NAMES[node.id]
            raise ValueError(f"Unknown name: {node.id}")
        if isinstance(node, ast.UnaryOp):
            if isinstance(node.op, ast.USub):
                return -_eval(node.operand)
            if isinstance(node.op, ast.UAdd):
                return _eval(node.operand)
            raise ValueError("Invalid unary operator")
        if isinstance(node, ast.BinOp):
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Add):
                return left + right
            if isinstance(node.op, ast.Sub):
                return left - right
            if isinstance(node.op, ast.Mult):
                return left * right
            if isinstance(node.op, ast.Div):
                if right == 0:
                    raise ValueError("Division by zero")
                return left / right
            if isinstance(node.op, ast.Pow):
                try:
                    return math.pow(left, right)
                except (ValueError, OverflowError):
                    raise ValueError("Invalid power")
            raise ValueError("Invalid binary operator")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function call")
            name = node.func.id
            if name not in ALLOWED_CALLS:
                raise ValueError(f"Unknown function: {name}")
            if not node.args or len(node.args) != 1:
                raise ValueError(f"Function {name} takes exactly one argument")
            arg = _eval(node.args[0])
            return apply_math_function(name, arg, deg_mode)
        raise ValueError("Invalid expression structure")

    result = _eval(tree.body)
    if isinstance(result, (int, float)):
        return float(result)
    raise ValueError("Invalid result type")
