"""Central registry of available hooks."""

from __future__ import annotations

from typing import Dict, Type

from hooks.base import Hook
from hooks.content_pruning import ContentPruningHook
from hooks.final_review import FinalReviewHook
from hooks.formula_overlap import FormulaOverlapHook
from hooks.image_text_overlap import ImageTextOverlapHook
from hooks.page_count import PageCountHook
from hooks.sparse_content import SparseContentHook
from hooks.table_overflow import TableOverflowHook
from hooks.vision_review import VisionReviewHook


HOOK_REGISTRY: Dict[str, Type[Hook]] = {
    PageCountHook.name: PageCountHook,
    FormulaOverlapHook.name: FormulaOverlapHook,
    ImageTextOverlapHook.name: ImageTextOverlapHook,
    TableOverflowHook.name: TableOverflowHook,
    VisionReviewHook.name: VisionReviewHook,
    SparseContentHook.name: SparseContentHook,
    ContentPruningHook.name: ContentPruningHook,
    FinalReviewHook.name: FinalReviewHook,
}


def get_hook(name: str) -> Type[Hook]:
    if name not in HOOK_REGISTRY:
        raise KeyError(f"Unknown hook: {name}. Available: {list(HOOK_REGISTRY)}")
    return HOOK_REGISTRY[name]


def list_hooks() -> list[str]:
    return sorted(HOOK_REGISTRY)
