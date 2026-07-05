# PoE2 Verisium Rune Overlay

An open-source Linux overlay for Path of Exile 2 (0.5+) that shows the current
market price of Verisium Runes, pulled live from [poe2scout](https://poe2scout.com).

## Status

Initial scaffold in place: capture, OCR, pricing client, and overlay window
are wired end to end, but the capture region/OCR tuning has not been
calibrated against the real game UI yet. Untested against actual gameplay.

## Goal

Continuously scan the runeshape panel and render a price overlay next to
every row at once (not a single hover+hotkey lookup), color-coded so the best
value is obvious at a glance — similar UX to
[RuneshapePriceChecker](https://github.com/Barragek0/RuneshapePriceChecker),
but built for Linux (that project is Windows-only: Windows OCR API +
PrintWindow capture).

Scoped specifically to Verisium Runes for v1.

## Platform approach

Target Linux via XWayland, not native Wayland — same trick tools like
Exiled Exchange use (force `XDG_SESSION_TYPE=x11` +
`--ozone-platform=x11`). This lets the overlay use plain X11 APIs
(XShm capture, override-redirect transparent window) instead of dealing
with `wlr-layer-shell` / portal permission prompts, which vary by
compositor and don't cover GNOME/KDE well.

## Running

Requires the `tesseract-ocr` system package installed (`tesseract` on PATH,
or set `tesseract_cmd` in config).

```sh
pip install -e .
cp config.example.toml config.toml   # then set [capture] region for your resolution
QT_QPA_PLATFORM=xcb XDG_SESSION_TYPE=x11 poe-rune-checker
```

The `QT_QPA_PLATFORM=xcb` / `XDG_SESSION_TYPE=x11` env vars force Qt onto
XWayland, same idea as forcing Electron apps to `--ozone-platform=x11` on a
Wayland session.

## Pricing data

Prices come from poe2scout's `Currencies/ByCategory` endpoint (`Category=verisium`),
confirmed working directly against the live API. A poe.ninja fallback was
planned but its documented endpoints 404 against the current site, so it's
not implemented — poe2scout is the only backend for now.

## License

MIT — see [LICENSE](LICENSE).
