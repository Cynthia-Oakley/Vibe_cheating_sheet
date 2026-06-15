"""Agent-in-the-loop visual review support.

This module lets the Harness pause after rendering, emit a review request
(containing PNG paths and a prompt), and later resume by applying a review
response written by an Agent or user.

No external VLM API is required: the Agent can look at the PNGs itself
(e.g. via ReadMediaFile) and return structured patches.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Union

from hooks.base import Patch, PatchKind


@dataclass
class ReviewRequest:
    md_path: str
    pdf_path: str
    typ_path: str
    png_paths: List[str]
    config: Dict[str, Any]
    hook_summary: List[Dict[str, Any]]
    prompt: str

    def to_json(self, path: Union[str, Path]) -> None:
        Path(path).write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def from_json(cls, path: Union[str, Path]) -> "ReviewRequest":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**data)


@dataclass
class ReviewResponse:
    decision: str  # "apply" or "skip"
    patches: List[Dict[str, Any]] = field(default_factory=list)
    notes: str = ""

    def to_json(self, path: Union[str, Path]) -> None:
        Path(path).write_text(json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def from_json(cls, path: Union[str, Path]) -> "ReviewResponse":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls(**data)

    def to_patches(self) -> List[Patch]:
        result = []
        for p in self.patches:
            result.append(Patch(
                kind=PatchKind(p.get("kind", "meta")),
                key=p["key"],
                value=p["value"],
                reason=p.get("reason", ""),
                auto_apply=p.get("auto_apply", True),
            ))
        return result


def write_response_template(path: Union[str, Path], request: ReviewRequest) -> None:
    """Write a response template next to the review request."""
    template = ReviewResponse(
        decision="apply",
        patches=[],
        notes="Add your observations here. If you want the Harness to adjust parameters, "
              "fill in the patches list with objects like "
              '{"kind": "meta", "key": "line_skip", "value": 1.05, "reason": "..."}',
    )
    template.to_json(path)
