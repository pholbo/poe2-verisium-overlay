"""Grab the bounded runeshape panel region from screen via X11 (mss)."""

from __future__ import annotations

import mss
from PIL import Image

from poe_rune_checker.config import CaptureConfig


class ScreenCapture:
    def __init__(self, config: CaptureConfig):
        self._config = config
        self._sct = mss.mss()

    def grab(self) -> Image.Image:
        region = {
            "left": self._config.offset_x,
            "top": self._config.offset_y,
            "width": self._config.width,
            "height": self._config.height,
        }
        shot = self._sct.grab(region)
        return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")

    def close(self) -> None:
        self._sct.close()
