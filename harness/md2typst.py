#!/usr/bin/env python3
"""
Compatibility wrapper for the legacy `md2typst.py` CLI.

The underlying logic has been refactored into the `harness` and `hooks`
packages. This script simply delegates to `harness.cli` so existing
workflows keep working.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make sibling packages importable when this script is run directly
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from harness.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
