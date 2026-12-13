# Airbnb-style annotated screenshot scenarios

20 populated page types × 7 states = 140 scenarios. There are three normal variants, an actual scrolled variant, and three popup states per page. This is an original approximation for GUI datasets, not an official Airbnb application or a live reservation service. All names, listings, ratings, prices, receipts, notifications, ads and bookings are synthetic.

## Deliverable

Each page has a Jinja `templates/<page>.html` entry point. Included are shared presentation partials, generator, local original vector illustrations, a font and its license, validation code and reports, and a thin runner for your existing shared pipeline. No common renderer, previews, screenshots or generated capture output is included.

The visible Google Chrome frame has four simulated tabs; Airbnb is always active in tab 3. On narrow widths the tab strip scrolls to keep tab 3 visible. This does not open real Chrome tabs or require an authenticated account. The renderer selects static states; buttons do not make real bookings, process payments, send messages, or upload files.

## Integration

Install this folder as `social_media/airbnb_simulator` beside your existing `social_media/common`. Install `requirements.txt` and your usual Playwright browser. Run from the directory containing `social_media`:

```bash
python -m social_media.airbnb_simulator.renderers.runner --page all --samples 1 --workers 4 --no-visualizations
python -m social_media.airbnb_simulator.renderers.runner --page search --states list map selected scrolled filters_dialog --viewports small_mobile laptop --no-visualizations
python -m social_media.airbnb_simulator.renderers.runner --page all --samples 3 --theme dark --assets-dir /path/to/assets/airbnb --no-visualizations
```

All states are selected by default for each page and sample. Higher sample counts preserve the complete state sweep. The optional asset root accepts photographs under `stays/` in PNG, JPG, JPEG or WebP format; original SVG house illustrations provide the offline fallback. Existing `all_common.render_page`, system-bar, palette, viewport and asset utilities remain external dependencies.

The runner requests `big_components` and `small_elements`. Regular scenes capture [0,25,50,75,100] scroll percentages. Explicit `scrolled` states use 45%; popups use the top position. The HTML for scrolled states also moves the document for standalone Jinja rendering. Chrome stays visible while the document scrolls. Tall popups scroll internally, keeping their header and close button reachable. Below-fold popup content needs an internal scroll to be visible; it is not expected in an initial viewport export.

## Annotation rules

- Plain text buttons annotate their text span bounds, excluding hit-target padding.
- Plain icon-and-text controls annotate the combined inner content as a button, plus the separate icon.
- Filled or outlined controls annotate their whole visible surface.
- Icon-only wrappers explicitly use `data-annotate="false"`, with no button label. Glyph-specific SVG view boxes and aspect ratios exclude click-target padding.
- Cards, sections, app bars, navigation, tabs, selected indicators, maps, images, inputs, checkboxes, switches, sliders, badges, avatars, logos and icons use the existing registry classes. Every review star is separately annotated.
- Popups and overlays use `data-occluder="false"`. The system status bar uses `data-annotation-skip="true"`. Modal/menu backgrounds are skipped; nonmodal cookie banners retain eligible background annotations.
- A fixed simulated mouse cursor is labeled as `icon`. Selected states include card highlights, calendar ranges and tab indicators. Notification cards and toast controls carry their own labels.

Every page includes at least two labeled fictional ads. The footer has an Airbnb-inspired logo and App Store/Google Play logo badges.

## Scope and verification

The state matrix covers discovery, search/map, listing details, amenities, reviews, photo tours, experiences, services, wishlists, trips, itinerary, messaging, notifications, profile/account, payment, checkout, help, host dashboard, host listings, host calendar, host reservations and guidebook. It represents selected diverse workflows, rather than all real Airbnb functionality.

`tests/validate.py` renders all states under light/dark reference themes and checks layouts at seven viewport sizes. It checks registry labels, the active third tab, ads per page, icon aspect ratios, button rules and popup containment. `tests/extractor_check.py` tests representative exports through your existing shared extractor; provide the parent of `social_media` on PYTHONPATH. Reports describe actual checks rather than claims of exhaustive annotation correctness.

```bash
python tests/validate.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/extractor_check.py --browser /path/to/chromium
```

Workflow references: [Wishlists](https://www.airbnb.com/help/article/1236), [Trip guest invitations](https://www.airbnb.com/help/article/1175), [Contacting hosts](https://www.airbnb.com/help/article/124). Artwork and layouts are local synthetic approximations.


## Cookie banner / notification annotation fix
See VALIDATION_NOTES.md for behavior and verification limits. The surface containers
are siblings of the skipped page background. Keep that structure when adding pages.
Run template checks: python tests/validate.py --templates-only
Run geometry checks: python tests/floating_surfaces.py
Set CHROMIUM_EXECUTABLE if using an installed Chromium instead of Playwright's browser.

## Airbnb-local occlusion adapter
Install the added renderers/annotation_renderer.py and renderers/occlusion.py, and use the updated runner.py. See VALIDATION_NOTES.md. No common source changes are required.
