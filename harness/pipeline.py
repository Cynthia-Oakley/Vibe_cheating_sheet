"""Main build pipeline: render -> compile -> hook feedback -> adapt -> repeat."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import fitz

from hooks.base import Patch, PatchKind, Severity
from hooks.context import BuildContext
from hooks.registry import get_hook
from harness.adaptive import AdaptiveEngine, format_report
from harness.compiler import compile_pdf, compile_png
from harness.config import SheetConfig
from harness.renderer import build_typst, md_to_typst_body, parse_md_with_yaml
from harness.review_loop import ReviewRequest, ReviewResponse


def get_page_count(pdf_path: str | Path) -> int:
    """Return number of pages in a PDF."""
    with fitz.open(str(pdf_path)) as doc:
        return doc.page_count


def _compile_pngs(ctx: BuildContext, typ_path: Path, png_path: Optional[Path]) -> None:
    """Compile PNG previews and store paths in ctx."""
    if png_path is None:
        png_path_guess = Path(ctx.pdf_path).parent / f"{Path(ctx.pdf_path).stem}_p{{n}}.png"
    else:
        png_path_guess = Path(png_path)
    if compile_png(typ_path, png_path_guess):
        ctx.png_paths = sorted(png_path_guess.parent.glob(
            png_path_guess.name.replace("{n}", "*")
        ))


def _run_hooks(ctx: BuildContext, engine: AdaptiveEngine) -> bool:
    """Run configured hooks and apply auto-patches. Returns True if all OK."""
    all_ok = True
    blocked_by_content = False
    for hook_name in ctx.config.harness.hooks:
        hook_cls = get_hook(hook_name)
        hook = hook_cls()
        result = hook.run(ctx)
        ctx.report.append(result)
        if result.severity in (Severity.WARN, Severity.ERROR):
            all_ok = False
            applied = engine.apply_patches(ctx, result)
            if not applied and any(
                p.kind == PatchKind.CONTENT and not p.auto_apply for p in result.patches
            ):
                blocked_by_content = True

    return all_ok and not blocked_by_content


def build(
    md_path: str | Path,
    pdf_path: str | Path | None = None,
    typ_path: str | Path | None = None,
    png_path: str | Path | None = None,
    review_patches: Optional[List[Patch]] = None,
    review_pause: bool = False,
) -> BuildContext:
    """
    Build a cheat sheet from Markdown to PDF, running hooks and adaptive density search.

    Args:
        review_patches: Optional patches from an Agent review to apply before rendering.
        review_pause: If True, stop after initial render and write a review request file.

    Returns the final BuildContext containing the report.
    """
    md_path = Path(md_path)
    if pdf_path is None:
        pdf_path = md_path.with_suffix(".pdf")
    else:
        pdf_path = Path(pdf_path)
    if typ_path is None:
        typ_path = md_path.with_suffix(".typ")
    else:
        typ_path = Path(typ_path)

    meta, body = parse_md_with_yaml(md_path)
    cfg = SheetConfig.from_meta(meta)

    # Apply Agent review patches if provided
    if review_patches:
        engine = AdaptiveEngine()
        for patch in review_patches:
            engine._apply_meta_patch(cfg, patch)

    ctx = BuildContext(meta=meta, config=cfg, body=body)
    engine = AdaptiveEngine()

    body_typst = md_to_typst_body(body, auto_block_tall_math=cfg.harness.auto_block_tall_math)

    for iteration in range(cfg.harness.max_iterations + 1):
        ctx.iteration = iteration

        # Render
        ctx.typst_src = build_typst(cfg, body_typst)
        with open(typ_path, "w", encoding="utf-8") as f:
            f.write(ctx.typst_src)

        # Compile PDF
        ok = compile_pdf(typ_path, pdf_path)
        if not ok:
            raise RuntimeError("Typst compilation failed")

        ctx.pdf_path = pdf_path
        ctx.page_count = get_page_count(pdf_path)

        # Compile PNG previews (needed by some overlap/vision hooks and Agent review)
        _compile_pngs(ctx, typ_path, png_path)

        # Run configured post-render hooks
        finished = _run_hooks(ctx, engine)

        if review_pause:
            # Emit review request and stop for Agent/user inspection
            request_path = md_path.with_suffix(".review_request.json")
            summary = [
                {"hook": r.hook_name, "severity": r.severity.value, "message": r.message}
                for r in ctx.report
            ]
            request = ReviewRequest(
                md_path=str(md_path),
                pdf_path=str(pdf_path),
                typ_path=str(typ_path),
                png_paths=[str(p) for p in ctx.png_paths],
                config=cfg.model_dump(),
                hook_summary=summary,
                prompt=(
                    "You are reviewing a cheat-sheet PDF rendered as page images. "
                    "Look for formula overlap, image/text overlap, table overflow, "
                    "or excessive empty space. "
                    "Return a review response file with decision 'apply' or 'skip' "
                    "and an optional list of META patches (e.g. line_skip, font_size, "
                    "image_width, columns)."
                ),
            )
            request.to_json(request_path)
            ctx.review_request_path = request_path
            return ctx

        if finished:
            break

        if engine.check_loop(ctx):
            break

    return ctx


__all__ = ["build", "format_report"]
