"""Smoke test: render a minimal cheat sheet and verify page count."""

import subprocess
import sys
import tempfile
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent.parent


def test_render_minimal_sheet():
    md = """---
title: Smoke Test
pages: 1
orientation: landscape
columns: 3
font_size: 9pt
line_skip: 1.0em
margin: 0.5cm
harness:
  hooks:
    - page_count
---

# Section A
- Item one
- Inline math: $E = mc^2$

# Section B
$$\\frac{d}{dx} x^n = n x^{n-1}$$

# Section C
| x | f(x) |
|--|--|
| 0 | 0 |
| 1 | 1 |
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        md_path = Path(tmpdir) / "smoke.md"
        pdf_path = Path(tmpdir) / "smoke.pdf"
        md_path.write_text(md, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "harness.cli", str(md_path), str(pdf_path)],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        assert pdf_path.exists()

        with fitz.open(str(pdf_path)) as doc:
            assert doc.page_count == 1
