"""Formula / text overlap detection hook."""

from __future__ import annotations

import re
from typing import List

import fitz

from hooks._geometry import get_text_lines, horizontal_overlap, overlap_area, overlap_ratio, vertical_gap
from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


# Typst inline math pattern after LaTeX->Typst conversion: $ ... $
_INLINE_MATH_RE = re.compile(r"\$\s*([^$]+?)\s*\$")
_TALL_TYPST_RE = re.compile(
    r"(frac\(|sqrt\(|sum|product|integral|lim|binom|substack|overset|underset)"
)


class FormulaOverlapHook(Hook):
    """
    Detect overlapping text/formula blocks in the rendered PDF.

    Strategy:
      - L1 (source): scan Typst source for remaining tall inline math and warn.
      - L3 (bbox): use PyMuPDF to find text blocks whose bounding boxes overlap.
      - Proposes density patches (line_skip increase) if overlap is found.
    """

    name = "formula_overlap"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config
        threshold = cfg.harness.overlap.iou_threshold
        min_gap = cfg.harness.overlap.min_vertical_gap_pt
        area_threshold = cfg.harness.overlap.overlap_area_threshold

        # L1 source-level check
        src_issues = self._source_check(ctx.typst_src or "")

        # L3 bbox check
        bbox_issues: List[dict] = []
        if ctx.pdf_path and ctx.pdf_path.exists():
            bbox_issues = self._bbox_check(ctx.pdf_path, threshold, min_gap, area_threshold)

        issues = src_issues + bbox_issues
        if not issues:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No formula/text overlap detected.",
            )

        patches = self._propose_patches(cfg)
        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR,
            message=f"Detected {len(issues)} overlap/issue(s); tightening vertical spacing.",
            details={"issues": issues[:10]},
            patches=patches,
        )

    def _source_check(self, typst_src: str) -> List[dict]:
        """Find tall inline math that was not promoted to block level."""
        issues = []
        for m in _INLINE_MATH_RE.finditer(typst_src):
            expr = m.group(1)
            # Skip if already wrapped in a block
            before = typst_src[max(0, m.start() - 60) : m.start()]
            if "#block" in before or "#align" in before:
                continue
            if _TALL_TYPST_RE.search(expr):
                issues.append({
                    "kind": "tall_inline_math",
                    "expr": expr[:80],
                    "pos": m.start(),
                })
        return issues

    def _bbox_check(self, pdf_path, threshold: float, min_gap: float, area_threshold: float) -> List[dict]:
        issues = []
        with fitz.open(str(pdf_path)) as doc:
            for page_idx, page in enumerate(doc, start=1):
                lines = get_text_lines(page)
                if not lines:
                    continue
                heights = [r[3] - r[1] for r, _ in lines]
                median_h = sorted(heights)[len(heights) // 2]
                tall_threshold = max(median_h * 1.4, median_h + 2)

                n = len(lines)
                for i in range(n):
                    for j in range(i + 1, n):
                        a, text_a = lines[i]
                        b, text_b = lines[j]
                        h_a = a[3] - a[1]
                        h_b = b[3] - b[1]
                        # Skip pairs where both lines are of normal height
                        if h_a < tall_threshold and h_b < tall_threshold:
                            continue
                        h_overlap = horizontal_overlap(a, b)
                        if h_overlap <= 0:
                            continue
                        area = overlap_area(a, b)
                        if area < area_threshold:
                            continue
                        ratio = overlap_ratio(a, b)
                        if ratio > threshold:
                            issues.append({
                                "page": page_idx,
                                "kind": "text_line_overlap",
                                "overlap_ratio": round(ratio, 4),
                                "vertical_gap_pt": round(vertical_gap(a, b), 2),
                                "overlap_area": round(area, 2),
                                "text_a": text_a[:60],
                                "text_b": text_b[:60],
                            })
        return issues

    def _propose_patches(self, cfg) -> List[Patch]:
        patches = []
        if cfg.line_skip < cfg.harness.limits.line_skip_max:
            patches.append(Patch(
                kind=PatchKind.META, key="line_skip",
                value=min(cfg.harness.limits.line_skip_max, round(cfg.line_skip + 0.05, 3)),
                reason="Increase line spacing to relieve formula/text overlap.",
            ))
        else:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="shorten_formulas",
                value=1,
                reason="Line spacing already at maximum; consider shortening or removing tall formulas.",
                auto_apply=False,
            ))
        return patches
