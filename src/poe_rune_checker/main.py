"""Entry point: wires capture -> OCR -> pricing -> overlay into a scan loop."""

from __future__ import annotations

import sys
from pathlib import Path

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

from poe_rune_checker.capture import ScreenCapture
from poe_rune_checker.config import Config, DEFAULT_CONFIG_PATH
from poe_rune_checker.ocr import scan_rows
from poe_rune_checker.overlay import OverlayLabel, OverlayWindow
from poe_rune_checker.pricing import PricingClient


def run() -> None:
    if not DEFAULT_CONFIG_PATH.exists():
        print(
            f"No {DEFAULT_CONFIG_PATH} found. Copy config.example.toml to "
            f"{DEFAULT_CONFIG_PATH} and adjust the [capture] region for your setup.",
            file=sys.stderr,
        )
        sys.exit(1)

    config = Config.load(DEFAULT_CONFIG_PATH)

    capture = ScreenCapture(config.capture)
    pricing = PricingClient(config.pricing)

    app = QApplication(sys.argv)
    overlay = OverlayWindow(config.capture, config.overlay)
    overlay.show()

    def tick() -> None:
        frame = capture.grab()
        rows = scan_rows(frame, config.ocr)

        labels: list[OverlayLabel] = []
        for row in rows:
            price = pricing.get_price(row.text)
            if price is None:
                continue
            color = pricing.threshold_color(price.current_price)
            labels.append(
                OverlayLabel(
                    left=row.left,
                    top=row.top,
                    width=row.width,
                    height=row.height,
                    text=f"{price.current_price:.1f}",
                    color=color,
                )
            )
        overlay.set_labels(labels)

    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(config.capture.scan_interval_ms)

    try:
        sys.exit(app.exec())
    finally:
        capture.close()


if __name__ == "__main__":
    run()
