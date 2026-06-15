"""Sparse content detection hook."""

from __future__ import annotations

from typing import List

import fitz

from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


class SparseContentHook(Hook):
    """
    Detect pages that look too empty and propose density/comfort patches.

    Coverage is estimated as the union area of text blocks divided by the
    printable page area.
    """

    name = "sparse_content"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config
        threshold = cfg.harness.sparse.coverage_threshold

        if not (ctx.pdf_path and ctx.pdf_path.exists()):
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No PDF available for sparse-content check.",
            )

        coverages = []
        with fitz.open(str(ctx.pdf_path)) as doc:
            for page in doc:
                page_area = page.rect.width * page.rect.height
                margin_pt = cfg.margin * 28.35
                printable_area = (
                    (page.rect.width - 2 * margin_pt) *
                    (page.rect.height - 2 * margin_pt)
                )
                text_area = 0.0
                for block in page.get_text("dict")["blocks"]:
                    if block.get("type") != 0:
                        continue
                    x0, y0, x1, y1 = block["bbox"]
                    text_area += (x1 - x0) * (y1 - y0)
                if printable_area > 0:
                    coverages.append(min(1.0, text_area / printable_area))

        if not coverages:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No text found for coverage estimation.",
            )

        avg_coverage = sum(coverages) / len(coverages)
        if avg_coverage >= threshold:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message=f"Average text coverage {avg_coverage:.1%} meets threshold {threshold:.1%}.",
                details={"coverages": [round(c, 3) for c in coverages]},
            )

        patches = self._propose_patches(cfg)
        return HookResult(
            hook_name=self.name,
            severity=Severity.WARN,
            message=(
                f"Average text coverage {avg_coverage:.1%} is below threshold {threshold:.1%}. "
                "Sheet looks sparse; consider enlarging text or adding content."
            ),
            details={"coverages": [round(c, 3) for c in coverages]},
            patches=patches,
        )

    def _propose_patches(self, cfg) -> List[Patch]:
        patches = []
        lim = cfg.harness.limits
        if cfg.font_size < lim.font_size_max:
            patches.append(Patch(
                kind=PatchKind.META, key="font_size",
                value=min(lim.font_size_max, round(cfg.font_size + 0.5, 2)),
                reason="Increase font size to reduce empty space.",
            ))
        if cfg.line_skip < lim.line_skip_max:
            patches.append(Patch(
                kind=PatchKind.META, key="line_skip",
                value=min(lim.line_skip_max, round(cfg.line_skip + 0.05, 3)),
                reason="Increase line spacing to make the page look fuller.",
            ))
        if cfg.margin < lim.margin_max:
            patches.append(Patch(
                kind=PatchKind.META, key="margin",
                value=min(lim.margin_max, round(cfg.margin + 0.05, 3)),
                reason="Increase margin to concentrate content and reduce sparse appearance.",
            ))
        if cfg.image_width < lim.image_width_max:
            patches.append(Patch(
                kind=PatchKind.META, key="image_width",
                value=min(lim.image_width_max, cfg.image_width + 5.0),
                reason="Enlarge images to improve visual balance.",
            ))
        if cfg.columns > 1:
            patches.append(Patch(
                kind=PatchKind.META, key="columns",
                value=max(1, cfg.columns - 1),
                reason="Reduce columns to make each column less fragmented.",
            ))

        if not patches:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="add_content",
                value=1,
                reason="Density knobs exhausted; consider adding examples, definitions, or diagrams.",
                auto_apply=False,
            ))

        return patches
