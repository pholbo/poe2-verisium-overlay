"""Load and hold app configuration from a TOML file."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CONFIG_PATH = Path("config.toml")


@dataclass
class CaptureConfig:
    offset_x: int
    offset_y: int
    width: int
    height: int
    scan_interval_ms: int


@dataclass
class OcrConfig:
    language: str
    binarization_threshold: int
    enable_text_color_filtering: bool
    text_color_target_r: int
    text_color_target_g: int
    text_color_target_b: int
    text_color_tolerance: int
    text_color_max_luminance: int
    tesseract_cmd: str


@dataclass
class PricingConfig:
    source: str
    league: str
    display_currency: str
    refresh_interval_s: int
    red_threshold: float
    orange_threshold: float
    green_threshold: float


@dataclass
class OverlayConfig:
    always_on_top: bool
    click_through: bool


@dataclass
class Config:
    capture: CaptureConfig
    ocr: OcrConfig
    pricing: PricingConfig
    overlay: OverlayConfig

    @classmethod
    def load(cls, path: Path = DEFAULT_CONFIG_PATH) -> "Config":
        with path.open("rb") as f:
            data = tomllib.load(f)
        return cls(
            capture=CaptureConfig(**data["capture"]),
            ocr=OcrConfig(**data["ocr"]),
            pricing=PricingConfig(**data["pricing"]),
            overlay=OverlayConfig(**data["overlay"]),
        )
