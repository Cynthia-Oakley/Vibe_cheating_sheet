"""BuildContext shared between harness and hooks."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, List, Optional

from hooks.base import HookResult


@dataclass
class BuildContext:
    """Mutable build state passed to every hook and the adaptive engine."""

    meta: dict
    config: Optional[Any] = None
    ir: Optional[Any] = None
    body: Optional[str] = None
    typst_src: Optional[str] = None
    pdf_path: Optional[Path] = None
    png_paths: List[Path] = field(default_factory=list)
    review_request_path: Optional[Path] = None
    page_count: int = 0
    iteration: int = 0
    report: List[HookResult] = field(default_factory=list)

    def snapshot(self) -> dict:
        """Return a hashable snapshot of adjustable parameters for loop detection."""
        cfg = self.config
        if cfg is None:
            return {}
        return {
            "pages": cfg.pages,
            "columns": cfg.columns,
            "font_size": cfg.font_size,
            "line_skip": cfg.line_skip,
            "margin": cfg.margin,
            "image_width": cfg.image_width,
            "table_font_scale": cfg.table_font_scale,
        }
