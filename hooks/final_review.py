"""Final review / summary hook."""

from __future__ import annotations

from hooks.base import Hook, HookResult, Severity


class FinalReviewHook(Hook):
    """
    Aggregate all previous hook results and produce a final human-readable summary.

    This hook is meant to run last. It does not propose new patches; it only
    surfaces unresolved issues and, when no external VLM is configured, reminds
    the calling Agent to visually inspect the PNG previews.
    """

    name = "final_review"

    def run(self, ctx) -> HookResult:
        # Aggregate latest result per hook, excluding our own previous runs
        latest: dict[str, "HookResult"] = {}
        for r in ctx.report:
            if r.hook_name != self.name:
                latest[r.hook_name] = r
        unresolved = [
            r for r in latest.values()
            if r.severity in (Severity.WARN, Severity.ERROR)
        ]

        details = {
            "total_hooks_run": len(ctx.report),
            "unresolved_count": len(unresolved),
            "unresolved": [
                {"hook": r.hook_name, "severity": r.severity.value, "message": r.message}
                for r in unresolved
            ],
        }

        if not unresolved:
            msg = "All checks passed. No unresolved layout issues."
            if ctx.png_paths:
                msg += " You may still do a quick visual spot-check on the PNG previews."
            return HookResult(
                hook_name=self.name,
                severity=Severity.OK,
                message=msg,
                details=details,
            )

        lines = [f"{r.hook_name}: {r.message}" for r in unresolved]
        msg = (
            f"{len(unresolved)} unresolved issue(s) remain after adaptive loop.\n" +
            "\n".join(f"  - {line}" for line in lines)
        )
        if ctx.png_paths:
            msg += "\nPlease visually review the PNG previews for any subtle issues."

        return HookResult(
            hook_name=self.name,
            severity=Severity.ERROR if any(r.severity == Severity.ERROR for r in unresolved) else Severity.WARN,
            message=msg,
            details=details,
        )
