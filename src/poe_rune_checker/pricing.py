"""Fetch and cache Verisium Rune prices from poe2scout.

poe2scout's API is confirmed working (verified 2026-07-05):
  GET https://poe2scout.com/api/{realm}/Leagues/{league}/Currencies/ByCategory
      ?Category=verisium&PerPage=100

poe.ninja was the originally planned fallback, but its documented/scraped
endpoints (e.g. /poe2/api/economy/currencyexchange/overview) 404 against the
live site as of this writing - not wired in until a working endpoint is
confirmed. poe2scout is the sole backend for v1.
"""

from __future__ import annotations

import difflib
import time
from dataclasses import dataclass

import requests

from poe_rune_checker.config import PricingConfig

REALM = "poe2"
BASE_URL = "https://poe2scout.com/api"


@dataclass
class RunePrice:
    name: str
    current_price: float
    current_quantity: int


class PricingClient:
    def __init__(self, config: PricingConfig):
        self._config = config
        self._prices: dict[str, RunePrice] = {}
        self._last_fetch: float = 0.0

    def _fetch(self) -> None:
        url = f"{BASE_URL}/{REALM}/Leagues/{self._config.league}/Currencies/ByCategory"
        resp = requests.get(
            url,
            params={"Category": "verisium", "PerPage": 100},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()

        prices: dict[str, RunePrice] = {}
        for item in data["Items"]:
            name = item["Text"]
            prices[name.lower()] = RunePrice(
                name=name,
                current_price=item["CurrentPrice"],
                current_quantity=item["CurrentQuantity"],
            )
        self._prices = prices
        self._last_fetch = time.monotonic()

    def _ensure_fresh(self) -> None:
        stale = time.monotonic() - self._last_fetch > self._config.refresh_interval_s
        if not self._prices or stale:
            self._fetch()

    def get_price(self, ocr_text: str) -> RunePrice | None:
        """Match OCR'd item text (possibly noisy) to a known rune price."""
        self._ensure_fresh()
        if not self._prices:
            return None

        key = ocr_text.strip().lower()
        if key in self._prices:
            return self._prices[key]

        match = difflib.get_close_matches(key, self._prices.keys(), n=1, cutoff=0.6)
        return self._prices[match[0]] if match else None

    def threshold_color(self, price: float) -> str:
        """Return a color name for the given price using configured thresholds."""
        if price <= self._config.red_threshold:
            return "red"
        if price <= self._config.orange_threshold:
            return "orange"
        if price >= self._config.green_threshold:
            return "green"
        return "white"
