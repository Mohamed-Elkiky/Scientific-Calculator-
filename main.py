#!/usr/bin/env python3
"""Launcher for the Scientific Calculator."""
import sys
from pathlib import Path

# Allow running from repo root without installing the package
src = Path(__file__).resolve().parent / "src"
if src.exists() and str(src) not in sys.path:
    sys.path.insert(0, str(src))

from sci_calc.app import main

if __name__ == "__main__":
    main()
