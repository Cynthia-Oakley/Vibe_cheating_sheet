"""Image / text overlap detection hook."""

from __future__ import annotations

from typing import List

import fitz

from hooks._geometry import get_image_rects, get_text_blocks, iou, overlap_area
from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


class ImageTextOverlapHook(Hook):
    """Detect images whose bounding boxes overlap text blocks."""

    name = "image_text_overlap"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config
        threshold = cfg.harness.overlap.iou_threshold
        issues: List[dict] = []

        if not (ctx.pdf_path and ctx.pdf_path.exists()):
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No PDF available for image overlap check.",
            )

        with fitz.open(str(ctx.pdf_path)) as doc:
            for page_idx, page in enumerate(doc, start=1):
                images = get_image_rects(page)
                texts = get_text_blocks(page)
                for img_rect in images:
                    for text_rect, text in texts:
                        inter = iou(img_rect, text_rect)
                        area = overlap_area(img_rect, text_rect)
                        if inter > threshold or area > 100:
                            issues.append({
                                "page": page_idx,
                                "kind": "image_text_overlap",
                                "iou": round(inter, 4),
                                "overlap_area": round(area, 2),
                                "sample_text": text[:60],
                            })

        if not issues:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No image/text overlap detected.",
            )

        patches = self._propose_patches(cfg)
        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR,
            message=f"Detected {len(issues)} image/text overlap(s); shrinking images.",
            details={"issues": issues[:10]},
            patches=patches,
        )

    def _propose_patches(self, cfg) -> List[Patch]:
        patches = []
        if cfg.image_width > cfg.harness.limits.image_width_min:
            patches.append(Patch(
                kind=PatchKind.META, key="image_width",
                value=max(cfg.harness.limits.image_width_min, cfg.image_width - 5.0),
                reason="Shrink image width to avoid overlapping surrounding text.",
            ))
        else:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="relocate_image",
                value=1,
                reason="Image width already at minimum; consider relocating or removing the overlapping image.",
                auto_apply=False,
            ))
        return patches
