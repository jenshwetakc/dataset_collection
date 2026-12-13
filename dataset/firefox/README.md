# Firefox-inspired annotated UI fixtures

20 page templates and 120 named states, including 44 distinct popup types. This is an offline simulation for screenshot datasets. The Firefox-inspired browser chrome shows five simulated open tabs. It does not launch real Firefox tabs, send requests, install add-ons, or access accounts. Sponsored tiles, inline promotions, and the advertisement popup use fictional content and are labeled. The footer includes a Firefox-inspired mark and separately annotated App Store and Google Play marks.

Each page has a Jinja entry point in `templates/`. The shared partials use the existing `app_data`, `theme`, and `system` context. This archive includes templates, a generator, artwork and font assets, and an optional runner that calls your existing `social_media.common.all_common.render_page`. No previews, screenshots, or common renderer are bundled.

Place this directory at `social_media/firefox_simulator`. From the directory containing `social_media`:

```bash
python -m social_media.firefox_simulator.renderers.runner --page all --no-visualizations
python -m social_media.firefox_simulator.renderers.runner --page article --states article cookie_banner cookie_dialog ad_dialog --viewports small_mobile laptop --no-visualizations
```

The runner selects every available state for the chosen pages by default. It requests `big_components` and `small_elements` and captures regular pages at multiple scroll positions, with popup states captured at the top. Use `--theme light` or `--theme dark` for palette-generator runs; `reference` uses the bundled light palette. The generator's `reference_theme('dark')` supplies a fixed dark palette.

- Plain text buttons label the inner text content only; plain icon-and-text buttons label the combined content and retain a separate icon label.
- Filled and outlined buttons label the visible surface. Icon-only wrappers have `data-annotate="false"` and no button label. Their glyph-specific SVG view boxes avoid inheriting wrapper padding.
- Dialogs, drawers, popovers, and the cookie bottom sheet annotate their containers and applicable child icons, buttons, inputs, toggles, checkboxes, badges, tabs, cards and other registered classes.
- Overlay, popup, and system chrome use `data-occluder="false"`. The system bar is excluded with `data-annotation-skip="true"`. Modal, drawer, and menu states exclude the background scene; nonmodal cookie banners and find panels keep background annotations eligible under the shared visibility checks.
- Tall popup content scrolls internally to keep the header and close glyph reachable on small or landscape viewports.

See `STATES.md` for the full matrix. Visual references include [Firefox New Tab customization](https://support.mozilla.org/en-US/kb/customize-items-on-firefox-new-tab-page). Layouts are synthetic approximations, including responsive variants for screenshot capture.

Validation scripts under `tests/` render in memory. `validate.py --templates-only` checks all templates without a browser. `validate.py --browser /path/to/chromium` also checks layout at seven viewport sizes. With your shared extractor on the Python path, `extractor_check.py --browser /path/to/chromium` checks representative exports. The included JSON reports record the checks actually run.
