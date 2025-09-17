"""Pytest configuration ensuring the project root is importable regardless of entrypoint."""
from __future__ import annotations

import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

src_str = str(SRC)
if src_str not in sys.path:
    sys.path.insert(0, src_str)

root_str = str(ROOT)
if root_str not in sys.path:
    sys.path.insert(0, root_str)
