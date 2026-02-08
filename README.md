# Scientific Calculator

A polished, **mobile-inspired** Scientific Calculator desktop app built with Python and Tkinter. No external dependencies for the app—runs with the standard library only. Safe expression evaluation via AST whitelist (no `eval()`).

## Project structure

```
scientific-calculator/
  main.py                 # Run with: python main.py
  pyproject.toml
  src/
    sci_calc/
      __init__.py
      app.py              # Entry point wiring (UI ↔ core)
      __main__.py         # Run with: python -m sci_calc
      ui/
        theme.py          # Colors, fonts, metrics
        widgets.py        # RoundedButton, RoundedPanel, GradientBackground
        layout.py         # Builds UI tree, binds callbacks
      core/
        evaluator.py      # Safe AST evaluator
        functions.py      # Trig/deg-rad, factorial, domain checks
        formatting.py     # format_result + thresholds
        history.py        # History ring buffer
        state.py          # Calculator state + actions
  tests/
    test_evaluator.py
    test_formatting.py
    test_functions.py
```

## How to run

From the repo root (no install required):

```bash
python main.py
```

Or run as a module (after `pip install -e .` from repo root):

```bash
python -m sci_calc
```

**Requirements:** Python 3.9+. Standard library only: `tkinter`, `math`, `ast`.

## Tests

Install dev dependencies and run pytest:

```bash
pip install -e ".[dev]"
pytest
```

Tests cover: evaluator (operations, parentheses, power, division by zero, invalid nodes blocked), DEG/RAD trig (e.g. sin(30)=0.5 in DEG), and formatting (integers without .0, scientific thresholds).

## Overview

The UI matches a modern “mobile scientific calculator” look:

- **Full-window purple→pink gradient** background
- **Centered rounded-rectangle card** with a subtle shadow
- **Header:** “DEG” / “RAD” badge (yellow) on the left, “Scientific” (yellow) on the right
- **Display panel:** Dark rounded rectangle with expression line (top-left, small) and large result line
- **Rounded “pill” buttons** (Canvas-based): numbers in light gray/lavender, operators in blue, DEL/AC in magenta/pink, scientific keys with optional small yellow labels
- **D-pad cluster** (blue) for history navigation (up/down)
- **DRG** toggles DEG/RAD; **MODE** and **SHIFT** reserved for future use

## Features

- **Basic operations:** +, −, ×, ÷, parentheses, decimal, power (xʸ), square (x²)
- **Scientific functions:** sin, cos, tan; sin⁻¹, cos⁻¹, tan⁻¹; ln, log10; √, n!, 1/x, |x|
- **Constants:** π, e
- **Scientific notation:** E (e.g. `1E-3`) and keyboard input
- **DEG / RAD mode:** Toggle via **DRG**
- **History:** Last 12 results; **D-pad ↑/↓** to recall
- **Keyboard:** Digits, operators, Enter, Backspace, Escape, ^ for power
- **Safe evaluation:** AST whitelist only—no `eval()`
- **Friendly errors:** Domain error, division by zero, invalid expression in sub-display

## Keyboard shortcuts

| Key        | Action              |
|-----------|---------------------|
| `0`–`9`   | Digits              |
| `+` `-` `*` `/` `(` `)` `.` | Operators / decimal |
| `e` / `E` | Constant e / exponent (e.g. 1E-3) |
| `^`       | Power (`**`)        |
| `Enter`   | Evaluate            |
| `Backspace` | Delete last character |
| `Escape`  | Clear               |

## DEG / RAD mode

- **DEG:** Trig input in degrees; inverse trig return degrees.
- **RAD:** Trig input in radians; inverse trig return radians.

Use **DRG** or the header label to see the current mode.

## Screenshots

| Screenshot | Demo   |
|------------|--------|
| ![Screenshot](assets/screenshot.png) | ![Demo](assets/demo.gif) |

*(Add `assets/screenshot.png` and `assets/demo.gif` for a screenshot and a short demo animation.)*

## License

MIT. See [LICENSE](LICENSE).
