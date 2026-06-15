"""Page-count check hook."""

from __future__ import annotations

from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


class PageCountHook(Hook):
    """Compare rendered page count against the target and propose density patches."""

    name = "page_count"

    def run(self, ctx) -> HookResult:
        from harness.config import SheetConfig

        cfg: SheetConfig = ctx.config
        target = cfg.pages
        actual = ctx.page_count

        if actual == target:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message=f"Page count matches target: {actual}/{target}",
                details={"target": target, "actual": actual},
            )

        if actual < target:
            patches = self._underflow_patches(cfg)
            return HookResult(
                hook_name=self.name,
                severity=Severity.WARN,
                message=(
                    f"Rendered {actual} page(s), but target is {target}. "
                    "Sheet looks sparse; consider increasing font size or reducing columns."
                ),
                details={"target": target, "actual": actual},
                patches=patches,
            )

        # actual > target
        patches = self._overflow_patches(cfg)
        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR,
            message=(
                f"Rendered {actual} page(s), but target is {target}. "
                "Sheet overflows; density knobs will be tightened."
            ),
            details={"target": target, "actual": actual},
            patches=patches,
        )

    def _overflow_patches(self, cfg) -> list:
        from harness.config import SheetConfig
        cfg: SheetConfig
        lim = cfg.harness.limits
        patches = []

        if cfg.line_skip > lim.line_skip_min:
            patches.append(Patch(
                kind=PatchKind.META, key="line_skip",
                value=max(lim.line_skip_min, round(cfg.line_skip - 0.05, 3)),
                reason="Reduce line spacing to save vertical space.",
            ))
        if cfg.margin > lim.margin_min:
            patches.append(Patch(
                kind=PatchKind.META, key="margin",
                value=max(lim.margin_min, round(cfg.margin - 0.05, 3)),
                reason="Reduce page margin to enlarge printable area.",
            ))
        if cfg.image_width > lim.image_width_min:
            patches.append(Patch(
                kind=PatchKind.META, key="image_width",
                value=max(lim.image_width_min, cfg.image_width - 5.0),
                reason="Shrink images to free up column space.",
            ))
        if cfg.font_size > lim.font_size_min:
            patches.append(Patch(
                kind=PatchKind.META, key="font_size",
                value=max(lim.font_size_min, round(cfg.font_size - 0.5, 2)),
                reason="Reduce font size to fit more content per page.",
            ))
        if cfg.columns < lim.columns_max:
            patches.append(Patch(
                kind=PatchKind.META, key="columns",
                value=min(lim.columns_max, cfg.columns + 1),
                reason="Add a column to distribute overflow content.",
            ))

        if not patches:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="prune_low_priority",
                value=1,
                reason="Density knobs exhausted; consider removing low-priority items.",
                auto_apply=False,
            ))

        return patches

    def _underflow_patches(self, cfg) -> list:
        from harness.config import SheetConfig
        cfg: SheetConfig
        lim = cfg.harness.limits
        patches = []

        if cfg.line_skip < lim.line_skip_max:
            patches.append(Patch(
                kind=PatchKind.META, key="line_skip",
                value=min(lim.line_skip_max, round(cfg.line_skip + 0.05, 3)),
                reason="Increase line spacing to fill target pages more evenly.",
            ))
        if cfg.font_size < lim.font_size_max:
            patches.append(Patch(
                kind=PatchKind.META, key="font_size",
                value=min(lim.font_size_max, round(cfg.font_size + 0.5, 2)),
                reason="Increase font size to improve readability and fill pages.",
            ))
        if cfg.margin < lim.margin_max:
            patches.append(Patch(
                kind=PatchKind.META, key="margin",
                value=min(lim.margin_max, round(cfg.margin + 0.05, 3)),
                reason="Increase margin to reduce sparse appearance.",
            ))
        if cfg.image_width < lim.image_width_max:
            patches.append(Patch(
                kind=PatchKind.META, key="image_width",
                value=min(lim.image_width_max, cfg.image_width + 5.0),
                reason="Enlarge images to improve visual balance.",
            ))
        if cfg.columns > lim.columns_min:
            patches.append(Patch(
                kind=PatchKind.META, key="columns",
                value=max(lim.columns_min, cfg.columns - 1),
                reason="Reduce columns to make content less fragmented.",
            ))

        if not patches:
            patches.append(Patch(
                kind=PatchKind.CONTENT, key="add_content",
                value=1,
                reason="Density knobs exhausted; consider adding examples or definitions.",
                auto_apply=False,
            ))

        return patches
