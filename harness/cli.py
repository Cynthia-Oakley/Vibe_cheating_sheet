"""Command-line entry point for the cheat-sheet harness."""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure sibling packages (hooks, harness) are importable when running directly
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from harness.adaptive import format_report
from harness.pipeline import build
from harness.review_loop import ReviewRequest, ReviewResponse, write_response_template


def _usage() -> str:
    return (
        "Usage:\n"
        "  python -m harness.cli <input.md> [output.pdf]\n"
        "  python -m harness.cli <input.md> --review-pause\n"
        "  python -m harness.cli <input.md> --review-apply <response.json> [output.pdf]"
    )


def main(argv: list[str] | None = None) -> int:
    argv = argv or sys.argv[1:]
    if len(argv) < 1:
        print(_usage())
        return 1

    md_path = Path(argv[0])
    pdf_path: str | None = None
    review_pause = False
    review_response_path: Path | None = None

    i = 1
    while i < len(argv):
        arg = argv[i]
        if arg == "--review-pause":
            review_pause = True
            i += 1
        elif arg == "--review-apply":
            if i + 1 >= len(argv):
                print("Missing response file for --review-apply")
                return 1
            review_response_path = Path(argv[i + 1])
            i += 2
        elif not pdf_path and not arg.startswith("-"):
            pdf_path = arg
            i += 1
        else:
            print(f"Unknown argument: {arg}")
            print(_usage())
            return 1

    review_patches = None
    if review_response_path:
        resp = ReviewResponse.from_json(review_response_path)
        if resp.decision == "apply":
            review_patches = resp.to_patches()
        else:
            print("Review decision is 'skip'; no patches applied.")
            return 0

    ctx = build(
        md_path,
        pdf_path=pdf_path,
        review_patches=review_patches,
        review_pause=review_pause,
    )

    if review_pause and getattr(ctx, "review_request_path", None):
        req_path = ctx.review_request_path
        request = ReviewRequest.from_json(req_path)
        resp_path = req_path.with_suffix("").with_suffix(".review_response.json")
        write_response_template(resp_path, request)
        print("=" * 50)
        print("Review pause: please inspect the PNG previews and decide.")
        print(f"  Request:  {req_path}")
        print(f"  Template: {resp_path}")
        print("  Previews:")
        for p in ctx.png_paths:
            print(f"    {p}")
        print("\nThen run:")
        print(f"  python -m harness.cli {md_path} --review-apply {resp_path}")
        return 0

    print(f"PDF: {ctx.pdf_path}")
    print("=" * 50)
    print(format_report(ctx))

    if ctx.png_paths:
        print("Previews:")
        for p in ctx.png_paths:
            print(f"  {p}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
