"""Typst compiler wrapper."""

from __future__ import annotations

import subprocess
from pathlib import Path


def compile_pdf(typst_path: str | Path, pdf_path: str | Path) -> bool:
    """Compile Typst source to PDF."""
    result = subprocess.run(
        ["typst", "compile", str(typst_path), str(pdf_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Typst compile error: {result.stderr}")
        return False
    return True


def compile_png(typst_path: str | Path, png_path: str | Path, ppi: int = 150) -> bool:
    """Compile Typst source to PNG preview(s)."""
    result = subprocess.run(
        ["typst", "compile", "--format", "png", "--ppi", str(ppi), str(typst_path), str(png_path)],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Typst PNG compile error: {result.stderr}")
        return False
    return True
