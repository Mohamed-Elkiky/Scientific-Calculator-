"""History model: ring buffer of (expression, result) pairs."""
from __future__ import annotations


class History:
    """Fixed-size history of calculations."""

    def __init__(self, max_entries: int = 12) -> None:
        self._max = max_entries
        self._items: list[tuple[str, str]] = []

    def add(self, expr: str, result: str) -> None:
        self._items.insert(0, (expr, result))
        self._items = self._items[: self._max]

    def get(self, index: int) -> tuple[str, str] | None:
        if 0 <= index < len(self._items):
            return self._items[index]
        return None

    def entries(self) -> list[tuple[str, str]]:
        return list(self._items)
