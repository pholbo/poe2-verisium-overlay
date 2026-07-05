"""Transparent, click-through, always-on-top window that labels each rune
row with its price, color-coded so the best value stands out."""

from __future__ import annotations

from dataclasses import dataclass

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtWidgets import QWidget

from poe_rune_checker.config import CaptureConfig, OverlayConfig

_COLOR_MAP = {
    "red": QColor(255, 80, 80),
    "orange": QColor(255, 165, 0),
    "green": QColor(80, 255, 120),
    "white": QColor(230, 230, 230),
}


@dataclass
class OverlayLabel:
    left: int
    top: int
    width: int
    height: int
    text: str
    color: str = "white"


class OverlayWindow(QWidget):
    def __init__(self, capture: CaptureConfig, overlay: OverlayConfig):
        super().__init__()
        self._labels: list[OverlayLabel] = []

        flags = Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool
        if overlay.always_on_top:
            flags |= Qt.WindowType.WindowStaysOnTopHint
        flags |= Qt.WindowType.X11BypassWindowManagerHint
        self.setWindowFlags(flags)

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        if overlay.click_through:
            self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        self.setGeometry(
            capture.offset_x, capture.offset_y, capture.width, capture.height
        )

    def set_labels(self, labels: list[OverlayLabel]) -> None:
        self._labels = labels
        self.update()

    def paintEvent(self, _event) -> None:  # noqa: N802 (Qt override)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        font = QFont()
        font.setBold(True)
        font.setPointSize(11)
        painter.setFont(font)

        for label in self._labels:
            color = _COLOR_MAP.get(label.color, _COLOR_MAP["white"])
            text_x = label.left + label.width + 6
            text_y = label.top + label.height

            painter.setPen(QColor(0, 0, 0, 200))
            painter.drawText(text_x + 1, text_y + 1, label.text)
            painter.setPen(color)
            painter.drawText(text_x, text_y, label.text)

        painter.end()
