"""Table / wide content overflow detection hook."""

from __future__ import annotations

from typing import List

import fitz

from hooks._geometry import get_text_blocks
from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


class TableOverflowHook(Hook):
    """
    Detect text blocks (usually tables or wide formulas) that exceed the
    expected column width, indicating horizontal overflow.
    """

    name = "table_overflow"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config
        issues: List[dict] = []

        if not (ctx.pdf_path and ctx.pdf_path.exists()):
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No PDF available for table overflow check.",
            )

        with fitz.open(str(ctx.pdf_path)) as doc:
            for page_idx, page in enumerate(doc, start=1):
                page_w = page.rect.width
                page_h = page.rect.height
                # Margin in points: config margin is in cm
                margin_pt = cfg.margin * 28.35
                usable_w = page_w - 2 * margin_pt
                col_w = usable_w / max(1, cfg.columns)

                for bbox, text in get_text_blocks(page):
                    x0, y0, x1, y1 = bbox
                    w = x1 - x0
                    # Skip full-width headers or intentional spanning blocks
                    if w > page_w * 0.9:
                        continue
                    # Skip page-level title near top
                    if y0 < page_h * 0.08 and w > usable_w * 0.8:
                        continue

                    exceeds = w > col_w * 1.25 + 30
                    past_right = x1 > page_w - margin_pt + 5
                    past_left = x0 < margin_pt - 5

                    if exceeds or past_right or past_left:
                        issues.append({
                            "page": page_idx,
                            "kind": "table_overflow",
                            "width_pt": round(w, 2),
                            "column_width_pt": round(col_w, 2),
                            "exceeds": exceeds,
                            "past_right": past_right,
                            "past_left": past_left,
                            "sample_text": text[:80],
                        })

        if not issues:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No table/wide-content overflow detected.",
            )

        patches = self._propose_patches(cfg)
        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR,
            message=f"Detected {len(issues)} table/overflow issue(s); reducing table font scale.",
            details={"issues": issues[:10]},
            patches=patches,
        )

    def _propose_patches(self, cfg) -> List[Patch]:
        patches = []
        if cfg.table_font_scale > 0.60:
            patches.append(Patch(
                kind=PatchKind.META, key="table_font_scale",
                value=round(max(0.60, cfg.table_font_scale - 0.05), 3),
                reason="Reduce table font scale so wide tables fit within columns.",
            ))
        else:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="split_table",
                value=1,
                reason="Table font scale already at minimum; consider splitting or removing the table.",
                auto_apply=False,
            ))
        return patches
