"""Builds the calculator UI tree (card, header, display, buttons) and binds callbacks."""
from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from typing import Protocol

from sci_calc.ui.theme import (
    CARD_BG,
    CARD_PAD_BOTTOM,
    CARD_PAD_TOP,
    CARD_PAD_X,
    CTRL_BTN_H,
    CTRL_BTN_W,
    CURSOR_COLOR,
    DISPLAY_BG,
    DISPLAY_EXPRESSION_FG,
    DISPLAY_H,
    DISPLAY_RESULT_FG,
    DPAD_BTN_H,
    DPAD_BTN_W,
    EQUALS_H,
    FONT_EXPRESSION,
    FONT_HEADER,
    FONT_RESULT,
    GRID_GAP,
    HEADER_FG,
    HEADER_H,
    NUM_BTN_H,
    SCI_BTN_H,
)
from sci_calc.ui.widgets import RoundedButton, draw_rounded_rect


class CalculatorController(Protocol):
    """Protocol for the object that receives button events and provides display vars."""

    sub_display_text: tk.StringVar
    main_display_text: tk.StringVar
    deg_mode: tk.BooleanVar
    cursor_index: tk.IntVar

    def on_button(self, key: str) -> None: ...


def build_calculator_ui(card_frame: tk.Frame, controller: CalculatorController) -> None:
    """
    Build header, display panel, and button grid inside *card_frame*.

    Layout is split into five packed sections:
        header  →  display  →  ctrl+dpad  →  sci keys  →  numpad
    Each section uses its own grid so column counts don't interfere.
    """
    g = GRID_GAP // 2  # half-gap applied as padx/pady on each side of every button

    # ── Helper: create a RoundedButton in *parent* ───────────────
    def _btn(
        parent: tk.Misc,
        text: str,
        style: str,
        *,
        key: str | None = None,
        top_label: str | None = None,
        w: int = 48,
        h: int = 32,
    ) -> RoundedButton:
        return RoundedButton(
            parent,
            width=w,
            height=h,
            text=text,
            style=style,
            top_label=top_label,
            command=lambda: controller.on_button(key or text),
            bg=CARD_BG,
        )

    # ═══════════════════════════ 1. Header ════════════════════════
    header = tk.Frame(card_frame, bg=CARD_BG, height=HEADER_H)
    header.pack(fill=tk.X, padx=CARD_PAD_X, pady=(CARD_PAD_TOP, 4))
    header.pack_propagate(False)

    deg_label = tk.Label(header, text="DEG", fg=HEADER_FG, bg=CARD_BG, font=FONT_HEADER)
    deg_label.pack(side=tk.LEFT)
    tk.Label(
        header, text="Scientific", fg=HEADER_FG, bg=CARD_BG, font=FONT_HEADER
    ).pack(side=tk.RIGHT)

    controller.deg_mode.trace_add(
        "write",
        lambda *_: deg_label.config(
            text="DEG" if controller.deg_mode.get() else "RAD"
        ),
    )

    # ═══════════════════════════ 2. Display ═══════════════════════
    disp_container = tk.Frame(card_frame, bg=CARD_BG)
    disp_container.pack(fill=tk.X, padx=CARD_PAD_X, pady=(0, 6))

    panel_canvas = tk.Canvas(
        disp_container, height=DISPLAY_H, highlightthickness=0, bg=CARD_BG
    )
    panel_canvas.pack(fill=tk.X)

    def _redraw_display(_e: tk.Event | None = None) -> None:
        panel_canvas.delete("all")
        pw = disp_container.winfo_width() or 320
        draw_rounded_rect(panel_canvas, 0, 0, pw, DISPLAY_H, 14, DISPLAY_BG, DISPLAY_BG)

    disp_container.bind("<Configure>", _redraw_display)
    card_frame.after(100, _redraw_display)

    inner = tk.Frame(disp_container, bg=DISPLAY_BG, padx=12, pady=8)
    inner.place(in_=panel_canvas, x=0, y=0, relwidth=1, height=DISPLAY_H)

    # Sub-display (expression history line) — stays as a plain Label
    tk.Label(
        inner,
        textvariable=controller.sub_display_text,
        fg=DISPLAY_EXPRESSION_FG,
        bg=DISPLAY_BG,
        font=FONT_EXPRESSION,
        anchor=tk.W,
    ).pack(anchor=tk.W, fill=tk.X)

    # Main display — Canvas so we can draw the cursor overlay
    _family, _size, _weight = FONT_RESULT
    result_font = tkfont.Font(family=_family, size=_size, weight=_weight)
    fm = result_font.metrics()
    line_h = fm["ascent"] + fm["descent"]
    main_canvas_h = line_h + 10  # font height + small vertical padding

    main_canvas = tk.Canvas(
        inner, height=main_canvas_h, bg=DISPLAY_BG, highlightthickness=0
    )
    main_canvas.pack(anchor=tk.W, fill=tk.X)

    _TEXT_X = 1  # tiny left margin so text aligns with the Label above
    _text_y = main_canvas_h // 2  # vertical centre for anchor=W text

    # -- batched redraw (coalesces rapid StringVar / IntVar updates) --
    _redraw_pending = [False]

    def _render_main() -> None:
        """Redraw expression text and cursor highlight on the main canvas."""
        _redraw_pending[0] = False
        main_canvas.delete("all")

        text = controller.main_display_text.get()
        idx = controller.cursor_index.get()

        # Draw the expression / result text
        main_canvas.create_text(
            _TEXT_X, _text_y,
            text=text, anchor=tk.W,
            fill=DISPLAY_RESULT_FG, font=result_font,
        )

        # Draw cursor highlight when visible (idx >= 0)
        if idx < 0:
            return
        idx = max(0, min(idx, len(text)))

        cursor_x = _TEXT_X + result_font.measure(text[:idx])
        if idx < len(text):
            # Highlight the character at cursor
            char_w = result_font.measure(text[idx])
            cursor_w = max(char_w, 4)
        else:
            # Thin caret at end of text
            cursor_w = 3

        cursor_top = _text_y - line_h // 2 - 1
        cursor_bot = _text_y + line_h // 2 + 1

        main_canvas.create_rectangle(
            cursor_x, cursor_top,
            cursor_x + cursor_w, cursor_bot,
            outline=CURSOR_COLOR, width=1.5, fill="",
        )

    def _schedule_render(*_args: object) -> None:
        if not _redraw_pending[0]:
            _redraw_pending[0] = True
            main_canvas.after_idle(_render_main)

    # Redraw whenever the text or cursor position changes
    controller.main_display_text.trace_add("write", _schedule_render)
    controller.cursor_index.trace_add("write", _schedule_render)
    main_canvas.bind("<Configure>", _schedule_render)
    card_frame.after(150, _render_main)  # initial paint

    # ════════════════════ 3. Control row + D-pad ══════════════════
    ctrl_dpad = tk.Frame(card_frame, bg=CARD_BG)
    ctrl_dpad.pack(fill=tk.X, padx=CARD_PAD_X, pady=(0, g))

    # -- left: SHIFT / MODE / DRG --
    ctrl_left = tk.Frame(ctrl_dpad, bg=CARD_BG)
    ctrl_left.pack(side=tk.LEFT, anchor=tk.NW)

    for i, (txt, sty, key) in enumerate(
        [
            ("SHIFT", "small_orange", "SHIFT"),
            ("MODE", "small_blue", "MODE"),
            ("DRG", "small_dark", "DRG"),
        ]
    ):
        b = _btn(ctrl_left, txt, sty, key=key, w=CTRL_BTN_W, h=CTRL_BTN_H)
        b.grid(row=0, column=i, padx=(0 if i == 0 else g, 0), sticky="nsew")

    # -- right: D-pad cluster (compact 3×3 cross) --
    dpad_frame = tk.Frame(ctrl_dpad, bg=CARD_BG)
    dpad_frame.pack(side=tk.RIGHT, anchor=tk.NE)

    for r, c, txt, key in [
        (0, 1, "↑", "dp_up"),
        (1, 0, "←", "dp_left"),
        (1, 2, "→", "dp_right"),
        (2, 1, "↓", "dp_down"),
    ]:
        b = _btn(dpad_frame, txt, "dpad", key=key, w=DPAD_BTN_W, h=DPAD_BTN_H)
        b.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")

    for c in range(3):
        dpad_frame.grid_columnconfigure(c, minsize=DPAD_BTN_W + 2)
    for r in range(3):
        dpad_frame.grid_rowconfigure(r, minsize=DPAD_BTN_H + 2)

    # ═════════════════ 4. Scientific keys (3 × 6) ═════════════════
    sci_frame = tk.Frame(card_frame, bg=CARD_BG)
    sci_frame.pack(fill=tk.X, padx=CARD_PAD_X, pady=(0, g))

    sci_keys: list[tuple[int, int, str, str | None, str]] = [
        (0, 0, "sin", "sin⁻¹", "sin"),
        (0, 1, "cos", "cos⁻¹", "cos"),
        (0, 2, "tan", "tan⁻¹", "tan"),
        (1, 0, "sin⁻¹", None, "asin"),
        (1, 1, "cos⁻¹", None, "acos"),
        (1, 2, "tan⁻¹", None, "atan"),
        (2, 0, "ln", "Logn", "ln"),
        (2, 1, "log", None, "log10"),
        (2, 2, "√", None, "√"),
        (3, 0, "(", None, "("),
        (3, 1, ")", None, ")"),
        (3, 2, "1/x", None, "1/x"),
        (4, 0, "x²", None, "x²"),
        (4, 1, "xʸ", None, "xʸ"),
        (4, 2, "π", None, "π"),
        (5, 0, "e", None, "e"),
        (5, 1, "n!", None, "n!"),
        (5, 2, "|x|", None, "|x|"),
    ]

    for row, col, txt, top, key in sci_keys:
        b = _btn(sci_frame, txt, "sci", key=key, top_label=top, h=SCI_BTN_H)
        b.grid(row=row, column=col, padx=g, pady=g, sticky="nsew")

    for c in range(3):
        sci_frame.grid_columnconfigure(c, weight=1, uniform="sci")
    for r in range(6):
        sci_frame.grid_rowconfigure(r, minsize=SCI_BTN_H)

    # ═══════════════ 5. Numeric + operators + equals ══════════════
    num_frame = tk.Frame(card_frame, bg=CARD_BG)
    num_frame.pack(fill=tk.BOTH, expand=True, padx=CARD_PAD_X, pady=(0, CARD_PAD_BOTTOM))

    num_keys: list[tuple[int, int, str, str, str, int]] = [
        # (row, col, text, style, key, colspan)
        (0, 0, "7", "num", "7", 1),
        (0, 1, "8", "num", "8", 1),
        (0, 2, "9", "num", "9", 1),
        (0, 3, "DEL", "clear", "⌫", 1),
        (0, 4, "AC", "clear", "C", 1),
        (1, 0, "4", "num", "4", 1),
        (1, 1, "5", "num", "5", 1),
        (1, 2, "6", "num", "6", 1),
        (1, 3, "×", "op", "×", 1),
        (1, 4, "÷", "op", "÷", 1),
        (2, 0, "1", "num", "1", 1),
        (2, 1, "2", "num", "2", 1),
        (2, 2, "3", "num", "3", 1),
        (2, 3, "+", "op", "+", 1),
        (3, 0, "0", "num", "0", 2),
        (3, 2, ".", "num", ".", 1),
        (3, 3, "±", "op", "±", 1),
        (3, 4, "−", "op", "-", 1),
    ]

    for row, col, txt, sty, key, cs in num_keys:
        b = _btn(num_frame, txt, sty, key=key, h=NUM_BTN_H)
        b.grid(row=row, column=col, columnspan=cs, padx=g, pady=g, sticky="nsew")

    # Equals – tall button locked to bottom-right, spanning rows 2-3
    eq = _btn(num_frame, "=", "equals", key="=", h=EQUALS_H)
    eq.grid(row=2, column=5, rowspan=2, padx=g, pady=g, sticky="nsew")

    # Columns 0-4 share space equally; column 5 (equals) sizes to content
    for c in range(5):
        num_frame.grid_columnconfigure(c, weight=1, uniform="num")
    num_frame.grid_columnconfigure(5, weight=0)
    for r in range(4):
        num_frame.grid_rowconfigure(r, weight=1, minsize=NUM_BTN_H)
