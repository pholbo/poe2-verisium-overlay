"""Preprocess a captured frame and pull per-row item text out with tesseract."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pytesseract
from PIL import Image
from pytesseract import Output

from poe_rune_checker.config import OcrConfig


@dataclass
class RuneRow:
    text: str
    left: int
    top: int
    width: int
    height: int


def _preprocess(image: Image.Image, config: OcrConfig) -> Image.Image:
    rgb = np.asarray(image.convert("RGB"), dtype=np.int16)

    if config.enable_text_color_filtering:
        target = np.array(
            [config.text_color_target_r, config.text_color_target_g, config.text_color_target_b]
        )
        distance = np.abs(rgb - target).max(axis=2)
        luminance = (
            0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
        )
        is_text = (distance <= config.text_color_tolerance) & (
            luminance <= config.text_color_max_luminance
        )
        mask = np.where(is_text, 0, 255).astype(np.uint8)
        return Image.fromarray(mask, mode="L")

    gray = np.asarray(image.convert("L"), dtype=np.uint8)
    mask = np.where(gray <= config.binarization_threshold, 0, 255).astype(np.uint8)
    return Image.fromarray(mask, mode="L")


def scan_rows(image: Image.Image, config: OcrConfig) -> list[RuneRow]:
    """Run OCR on the captured panel and group words into item rows."""
    processed = _preprocess(image, config)

    kwargs = {}
    if config.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = config.tesseract_cmd

    data = pytesseract.image_to_data(
        processed, lang=config.language, output_type=Output.DICT, **kwargs
    )

    rows: dict[tuple[int, int, int], list[int]] = {}
    for i, text in enumerate(data["text"]):
        if not text.strip():
            continue
        key = (data["block_num"][i], data["par_num"][i], data["line_num"][i])
        rows.setdefault(key, []).append(i)

    result: list[RuneRow] = []
    for indices in rows.values():
        words = [data["text"][i] for i in indices]
        lefts = [data["left"][i] for i in indices]
        tops = [data["top"][i] for i in indices]
        rights = [data["left"][i] + data["width"][i] for i in indices]
        bottoms = [data["top"][i] + data["height"][i] for i in indices]
        result.append(
            RuneRow(
                text=" ".join(words).strip(),
                left=min(lefts),
                top=min(tops),
                width=max(rights) - min(lefts),
                height=max(bottoms) - min(tops),
            )
        )

    result.sort(key=lambda row: row.top)
    return result
