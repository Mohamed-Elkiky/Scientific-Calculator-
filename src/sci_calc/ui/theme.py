"""Colors, fonts, and layout metrics (single source of truth)."""
from __future__ import annotations

# ── Gradient ──────────────────────────────────────────────────────
GRADIENT_TOP = "#3d1e4a"
GRADIENT_BOTTOM = "#8b3a6b"

# ── Card ──────────────────────────────────────────────────────────
CARD_BG = "#2a2438"
CARD_SHADOW = "#1a1520"
CARD_RADIUS = 24
CARD_W = 340
CARD_H = 620
SHADOW_OFFSET = 8

# ── Window ────────────────────────────────────────────────────────
MIN_WIDTH = 380
MIN_HEIGHT = 680

# ── Layout metrics (all geometry lives here) ──────────────────────
CARD_PAD_X = 14           # horizontal padding inside card
CARD_PAD_TOP = 8          # top padding inside card
CARD_PAD_BOTTOM = 4       # bottom padding inside card
GRID_GAP = 4              # uniform gap between all buttons (padx/pady = GAP//2 per side)

HEADER_H = 28             # header row height
DISPLAY_H = 88            # display panel height

CTRL_BTN_W = 52           # SHIFT / MODE / DRG intrinsic width
CTRL_BTN_H = 28           # SHIFT / MODE / DRG height

DPAD_BTN_W = 28           # D-pad arrow button width
DPAD_BTN_H = 24           # D-pad arrow button height

SCI_BTN_H = 32            # scientific-key row height (width set by grid)

NUM_BTN_H = 40            # numeric / op / clear row height (width set by grid)
EQUALS_H = 2 * NUM_BTN_H + GRID_GAP  # = tall spanning 2 num rows + gap

# ── Display colors ────────────────────────────────────────────────
DISPLAY_BG = "#1a1625"
DISPLAY_EXPRESSION_FG = "#e0e0e0"
DISPLAY_RESULT_FG = "#ffffff"
CURSOR_COLOR = "#5b9fff"          # cursor highlight border in display

# ── Header ────────────────────────────────────────────────────────
HEADER_FG = "#f7e066"

# ── Button colors ─────────────────────────────────────────────────
BTN_NUM_BG = "#d4cee8"
BTN_NUM_FG = "#2a2438"
BTN_NUM_HOVER = "#e8e4f0"

BTN_OP_BG = "#5b7cff"
BTN_OP_FG = "#ffffff"
BTN_OP_HOVER = "#6c8eff"

BTN_CLEAR_BG = "#d946a6"
BTN_CLEAR_FG = "#ffffff"
BTN_CLEAR_HOVER = "#e91e8c"

BTN_EQUALS_BG = "#5b7cff"
BTN_EQUALS_FG = "#ffffff"
BTN_EQUALS_HOVER = "#6c8eff"

BTN_SCI_BG = "#3d3548"
BTN_SCI_FG = "#e0e0e0"
BTN_SCI_HOVER = "#4a4158"
BTN_SCI_LABEL_FG = "#f7e066"

BTN_SMALL_ORANGE_BG = "#c9762e"
BTN_SMALL_ORANGE_FG = "#ffffff"
BTN_SMALL_BLUE_BG = "#5b7cff"
BTN_SMALL_BLUE_FG = "#ffffff"
BTN_SMALL_DARK_BG = "#2a2438"
BTN_SMALL_DARK_FG = "#c0c0c0"

BTN_DPAD_BG = "#5b7cff"
BTN_DPAD_FG = "#ffffff"
BTN_DPAD_HOVER = "#6c8eff"

# ── Radii ─────────────────────────────────────────────────────────
CORNER_RADIUS = 12
BUTTON_RADIUS = 10

# ── Fonts ─────────────────────────────────────────────────────────
FONT_HEADER = ("Helvetica", 11, "bold")
FONT_EXPRESSION = ("Helvetica", 11)
FONT_RESULT = ("Helvetica", 22, "bold")
FONT_BUTTON = ("Helvetica", 12, "bold")
FONT_BUTTON_SMALL = ("Helvetica", 8)

# ── Backward-compat aliases (used nowhere, kept for safety) ──────
DISPLAY_HEIGHT = DISPLAY_H
CARD_PADDING = CARD_PAD_X


# ── Colour helpers ────────────────────────────────────────────────
def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def lerp_color(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return rgb_to_hex(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
