"""Adaptive engine: apply hook patches and avoid oscillation."""

from __future__ import annotations

from typing import Set

from hooks.base import Patch, PatchKind, Severity
from hooks.context import BuildContext
from harness.config import SheetConfig


class AdaptiveEngine:
    """Apply META patches automatically; require confirmation for CONTENT patches."""

    def __init__(self):
        self.seen_snapshots: Set[str] = set()

    def apply_patches(self, ctx: BuildContext, result) -> bool:
        """
        Apply auto-apply patches to ctx.config.
        Returns True if any patch was applied; False if blocked by non-auto content patch.
        """
        cfg: SheetConfig = ctx.config
        patches = result.patches
        applied_any = False

        # First, handle content-level patches that require user confirmation
        non_auto_content = [
            p for p in patches
            if p.kind == PatchKind.CONTENT and not p.auto_apply
        ]
        if non_auto_content:
            # Do not apply anything this round; signal that user input is needed
            return False

        for patch in patches:
            if patch.kind == PatchKind.META and patch.auto_apply:
                self._apply_meta_patch(cfg, patch)
                applied_any = True
            # IR / TYPST patches are reserved for future phases

        return applied_any

    def _apply_meta_patch(self, cfg: SheetConfig, patch: Patch) -> None:
        key = patch.key
        value = patch.value
        if key == "font_size":
            cfg.font_size = max(cfg.harness.limits.font_size_min,
                                min(cfg.harness.limits.font_size_max, float(value)))
        elif key == "line_skip":
            cfg.line_skip = max(cfg.harness.limits.line_skip_min,
                                min(cfg.harness.limits.line_skip_max, float(value)))
        elif key == "margin":
            cfg.margin = max(cfg.harness.limits.margin_min,
                             min(cfg.harness.limits.margin_max, float(value)))
        elif key == "image_width":
            cfg.image_width = max(cfg.harness.limits.image_width_min,
                                  min(cfg.harness.limits.image_width_max, float(value)))
        elif key == "columns":
            cfg.columns = max(cfg.harness.limits.columns_min,
                              min(cfg.harness.limits.columns_max, int(value)))
        elif key == "pages":
            cfg.pages = max(1, int(value))
        elif key == "table_font_scale":
            cfg.table_font_scale = max(0.60, min(1.50, float(value)))
        else:
            # Unknown meta key: keep it in extra metadata if needed
            pass

    def check_loop(self, ctx: BuildContext) -> bool:
        """Detect parameter oscillation / repetition."""
        snap = str(ctx.snapshot())
        if snap in self.seen_snapshots:
            return True
        self.seen_snapshots.add(snap)
        return False


def format_report(ctx: BuildContext) -> str:
    """Human-readable summary of the build loop."""
    lines = []
    lines.append(f"Target pages: {ctx.config.pages} | Rendered: {ctx.page_count}")
    lines.append(f"Iterations: {ctx.iteration}")
    lines.append("Final parameters:")
    cfg = ctx.config
    lines.append(f"  font_size={cfg.font_size}pt  line_skip={cfg.line_skip}em")
    lines.append(f"  margin={cfg.margin}cm  columns={cfg.columns}  image_width={cfg.image_width}%")
    lines.append(f"  table_font_scale={cfg.table_font_scale}")
    lines.append("Hook results:")
    for r in ctx.report:
        flag = r.severity.value.upper()
        lines.append(f"  [{flag}] {r.hook_name}: {r.message}")
        if r.patches:
            for p in r.patches:
                auto = "auto" if p.auto_apply else "ASK USER"
                lines.append(f"      -> {p.kind.value}.{p.key} = {p.value} ({auto})")
    return "\n".join(lines)
