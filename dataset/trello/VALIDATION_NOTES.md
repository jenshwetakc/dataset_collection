# Validation results

- 280 StrictUndefined template renders: 140 scenarios in light/dark reference themes.
- 1,960 Chromium layout cases across seven viewport sizes, with zero final reported failures.
- 16 representative exports through the supplied shared extractor: zero missing expected labels.
- Six board scroll checks: normal and scrolled states at 320×568, 390×844 and 1366×950. Scrolled cases moved both horizontally and vertically, reaching 42% document scroll within one percentage point. The second Chrome tab remained visible.
- Four pointer-bound checks: ordinary, selected, dragging and popup scenes. The exported icon bounds matched its actual SVG bounds.
- Two checks with a 24px bottom system bar confirmed navigation remains above that bar.
- Five internal visual inspections: desktop selected board, desktop dragging board, mobile board grid, small-phone card dialog and scrolled board. No screenshots are distributed.
- Observed 1366×950 board-scrolled capture: scrollY 849px and horizontal board scroll 516px.
- Python source parsed with Python 3.11 syntax rules.

The layout matrix uses a deterministic macOS-style system fixture. The extra bottom-system-bar checks use a fixture with bottom positioning. These are layout and annotation-contract checks, not pixel matching against real Trello or exhaustive verification of every possible exported box. The shared extractor applies its normal visibility/clipping rules. Tall popup content requires internal scrolling to export offscreen controls.
