"""Calculator state and actions (insert, delete, eval, cursor, toggles)."""
from __future__ import annotations

from sci_calc.core.evaluator import safe_eval
from sci_calc.core.formatting import format_result
from sci_calc.core.history import History


class CalculatorState:
    """Holds expression, cursor position, deg_mode, history and performs state transitions."""

    def __init__(self, history_max: int = 12) -> None:
        self.expression = ""
        self._cursor = 0
        self.deg_mode = True
        self._history = History(max_entries=history_max)

    # ── cursor property (always clamped to valid range) ───────────

    @property
    def cursor_index(self) -> int:
        """Cursor position, always clamped to [0, len(expression)]."""
        return max(0, min(self._cursor, len(self.expression)))

    @cursor_index.setter
    def cursor_index(self, value: int) -> None:
        self._cursor = max(0, min(value, len(self.expression)))

    # ── editing ───────────────────────────────────────────────────

    def insert(self, token: str) -> None:
        """Insert *token* at cursor position and advance cursor past it."""
        i = self.cursor_index
        self.expression = self.expression[:i] + token + self.expression[i:]
        self._cursor = i + len(token)

    def backspace(self) -> None:
        """Delete the character before the cursor (keyboard Backspace)."""
        i = self.cursor_index
        if i > 0:
            self.expression = self.expression[:i - 1] + self.expression[i:]
            self._cursor = i - 1

    def delete_at(self) -> None:
        """Delete the character at the cursor (keyboard Delete / forward-delete)."""
        i = self.cursor_index
        if i < len(self.expression):
            self.expression = self.expression[:i] + self.expression[i + 1:]
            # cursor stays; property getter will clamp if needed

    def delete_back(self) -> None:
        """Alias kept for backward compatibility."""
        self.backspace()

    def clear(self) -> None:
        self.expression = ""
        self._cursor = 0

    def set_expression(self, expr: str) -> None:
        """Replace expression and move cursor to end."""
        self.expression = expr
        self._cursor = len(expr)

    # ── cursor movement ───────────────────────────────────────────

    def move_left(self) -> None:
        self.cursor_index = self.cursor_index - 1

    def move_right(self) -> None:
        self.cursor_index = self.cursor_index + 1

    def move_home(self) -> None:
        self.cursor_index = 0

    def move_end(self) -> None:
        self.cursor_index = len(self.expression)

    # ── mode / eval ───────────────────────────────────────────────

    def toggle_deg_rad(self) -> None:
        self.deg_mode = not self.deg_mode

    def evaluate(self) -> tuple[str, str, bool]:
        """
        Evaluate current expression. Returns (sub_display, main_display, success).
        On success, state.expression is set to the result and history is updated.
        Cursor is moved to the end of the result.
        """
        expr = self.expression.strip()
        if not expr:
            return ("Enter an expression", "0", False)
        try:
            result = safe_eval(expr, self.deg_mode)
            result_str = format_result(result)
            self._history.add(expr, result_str)
            self.expression = result_str
            self._cursor = len(self.expression)
            return (f"{expr} =", result_str, True)
        except ValueError as e:
            return (str(e), "Error", False)

    def get_history_entry(self, index: int) -> tuple[str, str] | None:
        return self._history.get(index)

    @property
    def history(self) -> list[tuple[str, str]]:
        return self._history.entries()

    @staticmethod
    def button_key_to_token(key: str) -> str | None:
        """Return expression token for button key, or None if key is a special action."""
        if key in "0123456789.+-×÷()":
            return key.replace("×", "*").replace("÷", "/")
        if key == "√":
            return "sqrt("
        if key == "x²":
            return "**2"
        if key == "xʸ":
            return "**"
        if key == "π":
            return "pi"
        if key == "e":
            return "e"
        if key == "n!":
            return "factorial("
        if key == "1/x":
            return "recip("
        if key == "|x|":
            return "abs("
        if key == "EXP":
            return "E"
        if key in ("sin", "cos", "tan", "asin", "acos", "atan", "ln", "log10"):
            return f"{key}("
        return None
