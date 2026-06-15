"""Geometry helpers for overlap detection based on PyMuPDF."""

from __future__ import annotations

from typing import List, Tuple

import fitz


Rect = Tuple[float, float, float, float]


def _to_rect(obj) -> Rect:
    """Normalize fitz.Rect or dict to (x0, y0, x1, y1)."""
    if isinstance(obj, tuple):
        return obj
    if isinstance(obj, dict):
        return (obj["x0"], obj["y0"], obj["x1"], obj["y1"])
    return (obj.x0, obj.y0, obj.x1, obj.y1)


def overlap_area(a: Rect, b: Rect) -> float:
    ax0, ay0, ax1, ay1 = _to_rect(a)
    bx0, by0, bx1, by1 = _to_rect(b)
    iw = max(0.0, min(ax1, bx1) - max(ax0, bx0))
    ih = max(0.0, min(ay1, by1) - max(ay0, by0))
    return iw * ih


def iou(a: Rect, b: Rect) -> float:
    inter = overlap_area(a, b)
    if inter <= 0:
        return 0.0
    ax0, ay0, ax1, ay1 = _to_rect(a)
    bx0, by0, bx1, by1 = _to_rect(b)
    area_a = (ax1 - ax0) * (ay1 - ay0)
    area_b = (bx1 - bx0) * (by1 - by0)
    return inter / (area_a + area_b - inter + 1e-9)


def overlap_ratio(a: Rect, b: Rect) -> float:
    """Overlap area divided by the smaller rectangle area."""
    inter = overlap_area(a, b)
    if inter <= 0:
        return 0.0
    ax0, ay0, ax1, ay1 = _to_rect(a)
    bx0, by0, bx1, by1 = _to_rect(b)
    area_a = (ax1 - ax0) * (ay1 - ay0)
    area_b = (bx1 - bx0) * (by1 - by0)
    return inter / (min(area_a, area_b) + 1e-9)


def vertical_gap(a: Rect, b: Rect) -> float:
    """Vertical gap between two rects; negative if they overlap vertically."""
    _, ay0, _, ay1 = _to_rect(a)
    _, by0, _, by1 = _to_rect(b)
    if ay1 <= by0:
        return by0 - ay1
    if by1 <= ay0:
        return ay0 - by1
    return -min(ay1 - by0, by1 - ay0)


def horizontal_overlap(a: Rect, b: Rect) -> float:
    ax0, _, ax1, _ = _to_rect(a)
    bx0, _, bx1, _ = _to_rect(b)
    return max(0.0, min(ax1, bx1) - max(ax0, bx0))


def get_text_blocks(page: fitz.Page) -> List[Tuple[Rect, str]]:
    """Extract text blocks with bounding boxes from a page."""
    blocks = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        bbox = block["bbox"]
        text = " ".join(
            span["text"] for line in block["lines"] for span in line["spans"]
        )
        blocks.append((bbox, text))
    return blocks


def get_text_lines(page: fitz.Page) -> List[Tuple[Rect, str]]:
    """Extract individual text lines with bounding boxes."""
    lines = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            bbox = line["bbox"]
            text = "".join(span["text"] for span in line["spans"])
            lines.append((bbox, text))
    return lines


def get_image_rects(page: fitz.Page) -> List[Rect]:
    """Extract image bounding boxes from a page."""
    rects = []
    for img in page.get_images(full=True):
        # img is (xref, smask, width, height, bpc, colorspace, alt_cs, name)
        xref = img[0]
        try:
            rlist = page.get_image_rects(xref)
            rects.extend(rlist)
        except Exception:
            pass
    return rects
