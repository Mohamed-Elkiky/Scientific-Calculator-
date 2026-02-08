"""Entry point: wires UI and core, runs the app."""
from __future__ import annotations

import tkinter as tk

from sci_calc.core.state import CalculatorState
from sci_calc.ui.layout import build_calculator_ui
from sci_calc.ui.theme import (
    CARD_BG,
    CARD_H,
    CARD_RADIUS,
    CARD_SHADOW,
    CARD_W,
    GRADIENT_TOP,
    MIN_HEIGHT,
    MIN_WIDTH,
    SHADOW_OFFSET,
)
from sci_calc.ui.widgets import GradientBackground, draw_rounded_rect


def main() -> None:
    root = tk.Tk()
    root.title("Scientific Calculator")
    root.minsize(MIN_WIDTH, MIN_HEIGHT)
    root.configure(bg=GRADIENT_TOP)

    state = CalculatorState()
    sub_display_text = tk.StringVar(value="")
    main_display_text = tk.StringVar(value="0")
    deg_mode = tk.BooleanVar(value=True)
    cursor_index = tk.IntVar(value=-1)  # -1 = cursor hidden (placeholder mode)

    gradient = GradientBackground(root)
    canvas = gradient.canvas
    card_frame = tk.Frame(root, bg=CARD_BG, padx=0, pady=0)
    card_frame.place(x=0, y=0, width=CARD_W, height=CARD_H)

    def place_card(event: tk.Event | None = None) -> None:
        w = root.winfo_width()
        h = root.winfo_height()
        if event:
            w, h = event.width, event.height
        if w <= 1 or h <= 1:
            return
        cx = (w - CARD_W) // 2
        cy = (h - CARD_H) // 2
        card_frame.place(x=cx, y=cy, width=CARD_W, height=CARD_H)
        canvas.delete("card")
        sx, sy = cx + SHADOW_OFFSET, cy + SHADOW_OFFSET
        for sid in draw_rounded_rect(
            canvas, sx, sy, sx + CARD_W, sy + CARD_H, CARD_RADIUS, CARD_SHADOW, CARD_SHADOW
        ):
            canvas.addtag_withtag("card", sid)
        for cid in draw_rounded_rect(
            canvas, cx, cy, cx + CARD_W, cy + CARD_H, CARD_RADIUS, CARD_BG, CARD_BG
        ):
            canvas.addtag_withtag("card", cid)

    canvas.bind("<Configure>", place_card)
    canvas.after_idle(place_card)

    # ── sync: push state → display vars ──────────────────────────

    def sync() -> None:
        """Push expression + cursor from state into the display StringVar / IntVar."""
        if state.expression:
            main_display_text.set(state.expression)
            cursor_index.set(state.cursor_index)
        else:
            main_display_text.set("0")
            cursor_index.set(-1)

    # ── Controller ───────────────────────────────────────────────

    class Controller:
        def __init__(self) -> None:
            self.sub_display_text = sub_display_text
            self.main_display_text = main_display_text
            self.deg_mode = deg_mode
            self.cursor_index = cursor_index

        def on_button(self, key: str) -> None:
            # ── D-pad: cursor movement ──
            if key == "dp_left":
                state.move_left()
                sync()
                return
            if key == "dp_right":
                state.move_right()
                sync()
                return
            if key == "dp_up":
                state.move_home()
                sync()
                return
            if key == "dp_down":
                state.move_end()
                sync()
                return

            # ── Control keys ──
            if key in ("SHIFT", "MODE"):
                return
            if key == "DRG":
                state.toggle_deg_rad()
                deg_mode.set(state.deg_mode)
                return

            # ── Clear / delete ──
            if key == "C":
                state.clear()
                sub_display_text.set("")
                sync()
                return
            if key == "⌫":
                state.backspace()
                sync()
                return

            # ── Sign toggle (cursor-aware) ──
            if key == "±":
                ci = state.cursor_index
                if state.expression and state.expression[0] == "-":
                    state.expression = state.expression[1:]
                    state.cursor_index = max(0, ci - 1)
                else:
                    state.expression = "-" + state.expression
                    state.cursor_index = ci + 1
                sync()
                return

            # ── Evaluate ──
            if key == "=":
                sub_msg, main_msg, success = state.evaluate()
                sub_display_text.set(sub_msg)
                if success:
                    sync()
                else:
                    main_display_text.set(main_msg)
                    cursor_index.set(-1)
                return

            # ── Token insertion ──
            token = state.button_key_to_token(key)
            if token is not None:
                state.insert(token)
                sync()

    controller = Controller()
    build_calculator_ui(card_frame, controller)

    # ── Keyboard handler ─────────────────────────────────────────

    def on_key(event: tk.Event) -> str | None:
        keysym = event.keysym
        char = event.char

        # Cursor movement
        if keysym == "Left":
            state.move_left()
            sync()
            return "break"
        if keysym == "Right":
            state.move_right()
            sync()
            return "break"
        if keysym == "Home":
            state.move_home()
            sync()
            return "break"
        if keysym == "End":
            state.move_end()
            sync()
            return "break"

        # Deletion
        if keysym == "BackSpace":
            state.backspace()
            sync()
            return "break"
        if keysym == "Delete":
            state.delete_at()
            sync()
            return "break"

        # Evaluate
        if keysym in ("Return", "KP_Enter"):
            sub_msg, main_msg, success = state.evaluate()
            sub_display_text.set(sub_msg)
            if success:
                sync()
            else:
                main_display_text.set(main_msg)
                cursor_index.set(-1)
            return "break"

        # Clear
        if keysym == "Escape":
            state.clear()
            sub_display_text.set("")
            sync()
            return "break"

        # Character insertion
        if char and char in "0123456789.+-*/().":
            state.insert(char)
            sync()
            return "break"
        if char and char in "eE":
            state.insert(char)
            sync()
            return "break"
        if char == "^" or keysym == "asciicircum":
            state.insert("**")
            sync()
            return "break"

        return None

    root.bind("<Key>", on_key)
    root.mainloop()
