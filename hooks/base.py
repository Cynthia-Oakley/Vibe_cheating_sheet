"""Base classes and result types for cheat-sheet hooks."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, List


class Severity(Enum):
    OK = "ok"
    INFO = "info"
    WARN = "warn"
    ERROR = "error"


class PatchKind(Enum):
    META = "meta"            # adjust YAML-level meta / config knobs
    IR = "ir"                # adjust intermediate representation
    TYPST = "typst"          # patch Typst source directly
    CONTENT = "content"      # ask for content change (add/remove items)


@dataclass
class Patch:
    kind: PatchKind
    key: str
    value: Any
    reason: str
    auto_apply: bool = True   # if False, requires user confirmation


@dataclass
class HookResult:
    hook_name: str
    severity: Severity
    message: str
    details: dict = field(default_factory=dict)
    patches: List[Patch] = field(default_factory=list)


class Hook:
    """Base class for all diagnostic/adaptive hooks."""

    name: str = ""

    def run(self, ctx: "BuildContext") -> HookResult:  # type: ignore
        raise NotImplementedError
