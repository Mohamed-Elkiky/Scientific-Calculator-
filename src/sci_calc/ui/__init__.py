"""UI layer: theme, widgets, layout."""
from sci_calc.ui.layout import build_calculator_ui
from sci_calc.ui.theme import lerp_color
from sci_calc.ui.widgets import GradientBackground, RoundedButton, RoundedPanel, draw_rounded_rect

__all__ = [
    "build_calculator_ui",
    "GradientBackground",
    "RoundedButton",
    "RoundedPanel",
    "draw_rounded_rect",
    "lerp_color",
]
