"""Canvas-based widgets: GradientBackground, RoundedPanel, RoundedButton."""
from __future__ import annotations

import tkinter as tk
from typing import Any, Callable

from sci_calc.ui.theme import (
    BUTTON_RADIUS,
    DISPLAY_BG,
    GRADIENT_BOTTOM,
    GRADIENT_TOP,
    lerp_color,
)


def draw_rounded_rect(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r: float,
    fill: str,
    outline: str | None = None,
) -> list:
    """Draw a rounded rectangle on the canvas. Returns list of canvas item ids."""
    ids = []
    if outline is None:
        outline = fill
    r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
    if r <= 0:
        ids.append(canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline))
        return ids
    ids.append(canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=outline))
    ids.append(canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=outline))
    ids.append(
        canvas.create_arc(
            x1, y1, x1 + 2 * r, y1 + 2 * r, start=90, extent=90, fill=fill, outline=outline
        )
    )
    ids.append(
        canvas.create_arc(
            x2 - 2 * r, y1, x2, y1 + 2 * r, start=0, extent=90, fill=fill, outline=outline
        )
    )
    ids.append(
        canvas.create_arc(
            x2 - 2 * r, y2 - 2 * r, x2, y2, start=270, extent=90, fill=fill, outline=outline
        )
    )
    ids.append(
        canvas.create_arc(
            x1, y2 - 2 * r, x1 + 2 * r, y2, start=180, extent=90, fill=fill, outline=outline
        )
    )
    return ids


class GradientBackground:
    """Full-window vertical gradient (purple to pink)."""

    def __init__(self, parent: tk.Misc) -> None:
        self.canvas = tk.Canvas(parent, highlightthickness=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.bind("<Configure>", self._on_configure)

    def _on_configure(self, event: tk.Event) -> None:
        self._draw(event.width, event.height)

    def _draw(self, w: int, h: int) -> None:
        self.canvas.delete("all")
        if w <= 0 or h <= 0:
            return
        step = max(1, h // 120)
        for i in range(0, h + step, step):
            t = i / h
            color = lerp_color(GRADIENT_TOP, GRADIENT_BOTTOM, t)
            self.canvas.create_line(0, i, w, i, fill=color, width=step + 1)


class RoundedPanel(tk.Canvas):
    """Canvas that draws a rounded rectangle (e.g. display background)."""

    def __init__(
        self,
        parent: tk.Misc,
        width: int,
        height: int,
        radius: int = 12,
        fill: str = DISPLAY_BG,
        **kw: Any,
    ) -> None:
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kw)
        self._radius = radius
        self._fill = fill
        self._w = width
        self._h = height
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        draw_rounded_rect(self, 0, 0, self._w, self._h, self._radius, self._fill, self._fill)

    def resize(self, w: int, h: int) -> None:
        self._w = w
        self._h = h
        self.configure(width=w, height=h)
        self._redraw()


class RoundedButton(tk.Canvas):
    """Rounded button with optional top label, hover and press feedback."""

    STYLE_COLORS = {
        "num": ("#d4cee8", "#e8e4f0", "#2a2438"),
        "op": ("#5b7cff", "#6c8eff", "#ffffff"),
        "equals": ("#5b7cff", "#6c8eff", "#ffffff"),
        "clear": ("#d946a6", "#e91e8c", "#ffffff"),
        "sci": ("#3d3548", "#4a4158", "#e0e0e0"),
        "small_orange": ("#c9762e", "#c9762e", "#ffffff"),
        "small_blue": ("#5b7cff", "#6c8eff", "#ffffff"),
        "small_dark": ("#2a2438", "#4a4158", "#c0c0c0"),
        "dpad": ("#5b7cff", "#6c8eff", "#ffffff"),
    }
    SCI_LABEL_FG = "#f7e066"

    def __init__(
        self,
        parent: tk.Misc,
        width: int,
        height: int,
        text: str,
        style: str = "num",
        radius: int = BUTTON_RADIUS,
        top_label: str | None = None,
        command: Callable[[], None] | None = None,
        **kw: Any,
    ) -> None:
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kw)
        self._width = width
        self._height = height
        self._radius = min(radius, width // 2, height // 2)
        self._text = text
        self._top_label = top_label
        self._command = command
        self._style = style
        self._bg, self._hover_bg, self._fg = self.STYLE_COLORS.get(
            style, ("#3d3548", "#4a4158", "#e0e0e0")
        )
        self._disabled = False
        self._pressed = False
        self._hover = False
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda e: self._redraw())
        self._redraw()

    def _current_fill(self) -> str:
        if self._disabled:
            return lerp_color(self._bg, "#333", 0.5)
        if self._pressed or self._hover:
            return self._hover_bg
        return self._bg

    def _redraw(self, _event: tk.Event | None = None) -> None:
        w = self.winfo_width() or self._width
        h = self.winfo_height() or self._height
        if w <= 1 or h <= 1:
            w, h = self._width, self._height
        self.delete("all")
        r = min(self._radius, w // 2, h // 2)
        fill = self._current_fill()
        draw_rounded_rect(self, 0, 0, w, h, r, fill, fill)
        if self._top_label:
            self.create_text(
                w // 2, 10, text=self._top_label, fill=self.SCI_LABEL_FG, font=("Helvetica", 8)
            )
        y_offset = 12 if self._top_label else 0
        self.create_text(
            w // 2, h // 2 + y_offset // 2, text=self._text, fill=self._fg, font=("Helvetica", 12, "bold")
        )
        self.configure(cursor="hand2" if not self._disabled and self._command else "")

    def _on_enter(self, _e: tk.Event) -> None:
        self._hover = True
        self._redraw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hover = False
        self._pressed = False
        self._redraw()

    def _on_press(self, _e: tk.Event) -> None:
        if self._disabled or not self._command:
            return
        self._pressed = True
        self._redraw()

    def _on_release(self, e: tk.Event) -> None:
        was_pressed = self._pressed
        self._pressed = False
        self._redraw()
        if was_pressed and self._command and not self._disabled:
            if 0 <= e.x <= (self.winfo_width() or 0) and 0 <= e.y <= (self.winfo_height() or 0):
                self._command()

    def set_disabled(self, disabled: bool) -> None:
        self._disabled = disabled
        self._redraw()
