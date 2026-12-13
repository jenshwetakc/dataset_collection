# Validation results

- 280 StrictUndefined renders: 140 page/state scenarios × light/dark themes.
- 1,960 Chromium responsive layout cases: seven viewport sizes per scenario/theme. Zero final reported layout failures.
- 14 representative exports using the existing shared extractor: zero missing expected labels.
- 15 live scroll checks: 0%, 25%, 45%, 75%, 100% at 320×568, 390×844, and 1366×900. The left-side percentage matched document position within 1 percentage point.
- The active fifth Chrome tab remained in view in these checks.
- Four internal visual inspections: desktop home, mobile selected quiz, mobile scrolled catalog, small-phone filter popup. Screenshots are not included.
- Observed 390×844 scrolled scene: scrollY 4,748px with the indicator displaying 45%; ordinary filter popup scene reset to 0px and 0%.
- Python source parsed with Python 3.11 syntax rules.

Tests use a deterministic macOS-style system-bar fixture and Chromium. They check document/popup bounds, button contracts, icon aspect ratios, active tab, required ads and label presence. They do not establish pixel identity with real Coursera or exhaustive correctness of every possible exported box. Internally scrolled-off popup content needs scrolling before extraction.
