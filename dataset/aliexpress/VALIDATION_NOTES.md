# Validation results

- 280 StrictUndefined renders: 140 scenarios × light/dark reference themes.
- 1,960 Chromium layout cases across seven viewport dimensions. Zero final reported failures.
- 15 representative exports through the existing shared extractor: zero missing expected labels. Cases include cookie banner/preferences, filters, sort, product variants, gallery, shipping, coupon, review form, payment, confirmation, upload, notifications and footer.
- Nine document-scroll positions checked: 0%, 46%, and 100% at 320×568, 390×844 and 1366×950. Right-side thumb values matched scroll position within one percentage point.
- Page scrollbar Home/End keyboard behavior checked at all three viewport sizes.
- Review capture alignment checked at three viewport sizes using the runner’s anchor-measurement helper and the shared renderer’s percentage-scroll behavior. The review section remained at 110px from the viewport top, within 3px.
- Review feed checked at 0%, 45%, 100% in each viewport, plus ArrowDown keyboard scrolling. Both page and review slider annotations were exported.
- Three pointer cases checked against actual exported SVG bounds: normal, selected product and popup.
- Footer wordmark bounds checked to remain fitted, rather than spanning the footer.
- Four internal visual inspections: desktop home, mobile selected product, mobile scrolled reviews and small-phone cookie banner. No screenshots distributed.
- Python source parsed with Python 3.11 syntax rules.

The matrix uses a deterministic macOS-style system-bar fixture. These are layout, extraction and behavior checks, not exhaustive verification of every box or pixel comparison with real AliExpress. Offscreen/clipped popup and review elements require their relevant scroll region to be moved before extraction.
