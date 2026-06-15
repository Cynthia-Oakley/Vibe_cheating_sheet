"""Pydantic configuration model for cheat-sheet builds."""

from __future__ import annotations

from typing import Any, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _strip_unit(value: Any, unit: str) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if s.lower().endswith(unit.lower()):
        s = s[: -len(unit)].strip()
    return float(s)


class Limits(BaseModel):
    font_size_min: float = 5.5
    font_size_max: float = 10.0
    line_skip_min: float = 0.75
    line_skip_max: float = 1.2
    margin_min: float = 0.35
    margin_max: float = 1.0
    image_width_min: float = 30.0
    image_width_max: float = 80.0
    columns_min: int = 1
    columns_max: int = 6


class OverlapConfig(BaseModel):
    iou_threshold: float = 0.20          # overlap_ratio / IoU threshold
    min_vertical_gap_pt: float = 2.0     # reserved for future use
    overlap_area_threshold: float = 100.0 # ignore tiny overlaps (< 100 pt^2)


class SparseConfig(BaseModel):
    coverage_threshold: float = 0.55


class VisionConfig(BaseModel):
    enabled: bool = False
    provider: Literal["openai"] = "openai"
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: str = "gpt-4o-mini"
    prompt: str = (
        "You are reviewing a cheat-sheet PDF rendered as page images. "
        "Identify any visual layout issues such as: formula overlap, image/text overlap, "
        "table overflow, or excessive empty space. "
        "Return a concise JSON list with objects {\"severity\": \"warn|error\", \"message\": \"...\"}. "
        "If no issues, return an empty list."
    )


class HarnessConfig(BaseModel):
    max_iterations: int = 5
    density_search: bool = True
    auto_block_tall_math: bool = False  # promote risky inline math to block equations
    hooks: List[str] = Field(default_factory=lambda: ["page_count"])
    limits: Limits = Field(default_factory=Limits)
    overlap: OverlapConfig = Field(default_factory=OverlapConfig)
    sparse: SparseConfig = Field(default_factory=SparseConfig)
    vision: VisionConfig = Field(default_factory=VisionConfig)


class SheetConfig(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str = "Cheat Sheet"
    course: Optional[str] = None
    pages: int = 1
    orientation: Literal["landscape", "portrait"] = "landscape"
    columns: int = 3
    font_size: float = 8.0          # stored in pt
    line_skip: float = 1.0          # stored in em
    margin: float = 0.65            # stored in cm
    theme: str = "default"
    image_width: float = 55.0       # stored in %
    table_font_scale: float = 0.88  # table cell font size = base * scale
    harness: HarnessConfig = Field(default_factory=HarnessConfig)

    @field_validator("font_size", mode="before")
    @classmethod
    def _parse_font_size(cls, v):
        return _strip_unit(v, "pt")

    @field_validator("line_skip", mode="before")
    @classmethod
    def _parse_line_skip(cls, v):
        return _strip_unit(v, "em")

    @field_validator("margin", mode="before")
    @classmethod
    def _parse_margin(cls, v):
        return _strip_unit(v, "cm")

    @field_validator("image_width", mode="before")
    @classmethod
    def _parse_image_width(cls, v):
        return _strip_unit(v, "%")

    @field_validator("table_font_scale", mode="before")
    @classmethod
    def _parse_table_font_scale(cls, v):
        return _strip_unit(v, "")

    @classmethod
    def from_meta(cls, meta: dict) -> "SheetConfig":
        return cls.model_validate(meta)
