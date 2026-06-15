"""Content pruning suggestion hook."""

from __future__ import annotations

import re
from typing import List, Tuple

from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


_LOW_PRIORITY_KEYWORDS = ["判断", "应试", "样卷", "optional", "附录", "练习", "quiz", "判断题"]


class ContentPruningHook(Hook):
    """
    When the sheet still overflows after all density knobs are exhausted,
    suggest low-priority sections that could be removed.
    """

    name = "content_pruning"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config

        if ctx.page_count <= cfg.pages:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="No pruning needed; page count is within target.",
            )

        if self._has_density_room(cfg):
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message="Page count exceeds target, but density knobs are not exhausted yet.",
            )

        if not ctx.body:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message="Page count exceeds target and no body text available to suggest pruning.",
            )

        excess_pages = ctx.page_count - cfg.pages
        candidates = self._find_candidates(ctx.body, excess_pages)

        if not candidates:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message="No obvious low-priority sections found to prune.",
            )

        candidate_text = "; ".join(f"{title} (~{lines} lines)" for title, lines in candidates)
        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR,
            message=(
                f"Rendered {ctx.page_count} pages but target is {cfg.pages}. "
                f"Consider removing: {candidate_text}"
            ),
            details={"candidates": [{"title": t, "lines": l} for t, l in candidates]},
            patches=[Patch(
                kind=PatchKind.CONTENT, key="prune_sections",
                value=[t for t, _ in candidates],
                reason="Density knobs exhausted; removing these sections should bring the sheet to target pages.",
                auto_apply=False,
            )],
        )

    def _has_density_room(self, cfg) -> bool:
        lim = cfg.harness.limits
        return (
            cfg.line_skip > lim.line_skip_min or
            cfg.margin > lim.margin_min or
            cfg.image_width > lim.image_width_min or
            cfg.font_size > lim.font_size_min or
            cfg.columns < 6 or
            cfg.table_font_scale > 0.60
        )

    def _find_candidates(self, body: str, excess_pages: int) -> List[Tuple[str, int]]:
        # Split body into top-level sections (# heading)
        raw_sections = re.split(r"\n(?=# )", body.strip())
        sections = []
        for sec in raw_sections:
            lines = sec.splitlines()
            if not lines:
                continue
            title_match = re.match(r"^#\s+(.+)", lines[0])
            if not title_match:
                continue
            title = title_match.group(1).strip()
            # Rough line count of the section body
            line_count = len([l for l in lines[1:] if l.strip()])
            priority = 5
            lower_title = title.lower()
            for kw in _LOW_PRIORITY_KEYWORDS:
                if kw.lower() in lower_title:
                    priority = 9
                    break
            sections.append((title, line_count, priority))

        # Sort by priority descending, then by length descending
        sections.sort(key=lambda x: (x[2], x[1]), reverse=True)

        # Estimate lines per page (very rough)
        lines_per_page = 80
        lines_to_remove = excess_pages * lines_per_page

        candidates = []
        removed = 0
        for title, line_count, _ in sections:
            if removed >= lines_to_remove:
                break
            candidates.append((title, line_count))
            removed += line_count

        return candidates
