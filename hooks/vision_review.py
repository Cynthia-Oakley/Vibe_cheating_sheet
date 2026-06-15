"""Vision-Language Model final review hook (fallback)."""

from __future__ import annotations

from hooks._vision_client import OpenAIVisionClient, VisionClientError
from hooks.base import Hook, HookResult, Patch, PatchKind, Severity


class VisionReviewHook(Hook):
    """
    Send rendered page PNGs to a vision-language model for a final visual check.

    This is intended as a fallback / safety net when rule-based hooks miss
    subtle overlap or readability issues.
    """

    name = "vision_review"

    def run(self, ctx) -> HookResult:
        cfg = ctx.config.harness.vision
        if not cfg.enabled:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message="Vision review is disabled (set harness.vision.enabled=true to enable).",
            )

        if not ctx.png_paths:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message="No PNG previews available for vision review.",
            )

        # Only call an external VLM if an explicit API key is provided.
        # Otherwise, ask the calling Agent (which is itself a VLM) to review.
        if not cfg.api_key:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message=(
                    "Vision review enabled but no explicit API key provided. "
                    "Please ask the calling Agent (you) to visually review the PNG previews."
                ),
                details={
                    "prompt": cfg.prompt,
                    "png_paths": [str(p) for p in ctx.png_paths],
                },
            )

        try:
            client = OpenAIVisionClient(
                api_key=cfg.api_key,
                base_url=cfg.base_url,
                model=cfg.model,
            )
            issues = client.review_images(ctx.png_paths, cfg.prompt)
        except VisionClientError as exc:
            return HookResult(
                hook_name=self.name,
                severity=Severity.INFO,
                message=str(exc),
            )

        if not issues:
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message="VLM did not detect any layout issues.",
            )

        # Map VLM findings to conservative patches
        patches = []
        has_overlap = any(
            "overlap" in issue.get("message", "").lower() or
            "overflow" in issue.get("message", "").lower()
            for issue in issues
        )
        if has_overlap and ctx.config.line_skip < ctx.config.harness.limits.line_skip_max:
            patches.append(Patch(
                kind=PatchKind.META, key="line_skip",
                value=min(ctx.config.harness.limits.line_skip_max, round(ctx.config.line_skip + 0.05, 3)),
                reason="VLM detected overlap/overflow; slightly increase line spacing.",
            ))

        severities = [issue.get("severity", "warn").lower() for issue in issues]
        max_sev = Severity.ERROR if "error" in severities else Severity.WARN

        return HookResult(
            hook_name=self.name,
            severity=max_sev,
            message=f"VLM detected {len(issues)} visual issue(s).",
            details={"issues": issues[:10]},
            patches=patches,
        )
