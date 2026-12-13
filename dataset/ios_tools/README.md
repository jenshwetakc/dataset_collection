# iOS Measure, Magnifier, Notes and Files

26 page entry templates, 156 named states. Each app has its own layout and workflows; shared chrome, controls and sheets are implemented once. See `page_states.json` for the full catalog and `RESEARCH.md` for Apple sources and design decisions.

## Install into the existing project

Copy the `ios_tools` directory into your existing `social_media` package, beside `common`. Install `requirements.txt` in that project's Python environment. Run `social_media/ios_tools/run.py` in PyCharm, or from the directory containing `social_media`:

```bash
python -m social_media.ios_tools --samples 1 --viewports small_mobile standard_iphone
python -m social_media.ios_tools --apps files --pages files_folder --states grid list selected --samples 1
```

The defaults in `config.py` run **all states** of all pages with one sample on each selected viewport. This is a large capture batch. Narrow `PAGE_NAMES`, `STATE_NAMES` and `SELECTED_VIEWPORTS` while developing. There are no required command-line arguments when running in PyCharm.

Your existing renderer is imported from `COMMON_RENDERER_MODULE='social_media.common.all_common'`. If your `render_page` is elsewhere, change that setting. No common renderer is included or modified. The call uses the keyword API you supplied, with `context_key='app_data'`. The existing palette, viewport and dynamic system generators are imported from `social_media.common`. Camera scenes are static simulations, without requesting device permissions.

## Content and state behavior

- Measure: manual start/end points, rectangle and ruler overlays, level, person-height guide, capture review, units and sharing. Capture-history collection is an explicit synthetic extension.
- Magnifier: zoom, high contrast, torch, frozen captures, detection targets, saved activities, control customization and long recognized-text reading.
- Notes: folders, long lists and gallery, selected notes, tags, long rich editor with checklist/table/image states, scanner and collaborative activity.
- Files: Browse locations, Recents grid/list, folders, sort by size, downloads/progress/paused/errors, multipage document preview, tags, shared files and Recently Deleted.
- Each sample uses a local seeded Faker instance. Names, notes, file names, activity text and dates vary across samples while remaining reproducible. UI commands and workflow labels remain explicit.
- Documents and collections contain up to 96 records, 48 measurement captures, or 12 full document pages. Viewfinder pages intentionally keep the camera as the main surface instead of inventing long feeds. Native-range zoom and explicit right-hand scroll track/percentage are included.
- `INCLUDE_SYNTHETIC_PROMOTIONS=True` adds multiple labeled fictional sponsored cards in Notes and Files content. It defaults to True to include the requested advertising variants; set it to False for a native-style baseline. These cards are dataset augmentation, not a claim that Apple's utility apps contain ad inventory.
- Photography is bundled as embedded data URIs at render time; attribution URLs are in `assets/media_sources.json`. Camera detection and measurements are illustrative overlays, not ground-truth measurements of those photos. No live camera, biometric, AR or OCR engine is implemented.

## Annotation contract

Text-only button labels use an inner content span for text bounds. Unfilled icon-plus-text controls annotate the combined content span and retain the SVG icon. Filled/outlined labeled buttons annotate the entire visible button. Icon-only buttons use `annotate="false"` and `data-annotate="false"`, with only the SVG annotated. Icons have explicit 22×22 fallback attributes; status icons are 16×16 in CSS. Classes are supplied as names to your existing registry.

App bar, navigation bar, status bar, documents, images, cards, dialogs, bottom sheets, sliders, progress bars, checkboxes and tags have semantic attributes. `scene.js` prefixes each semantic with page/state and adds a unique index. Run `window.iosToolsDebug()` in DevTools for element bounds/classes/skip state. The application subtree is marked `data-annotation-skip=true` while modal sheets are visible; sheets and scrims have `data-occluder=false`. Background and modal annotations are therefore separate, provided the existing extractor honors ancestor skip flags. Final bounding boxes and profile selection remain the responsibility of your common renderer.

## Validation

```bash
pip install -r social_media/ios_tools/requirements-dev.txt
python social_media/ios_tools/tests/validate.py
python social_media/ios_tools/tests/mock_runner.py
python social_media/ios_tools/tests/browser_styles.py
```

The first check renders all states in light and dark themes with StrictUndefined, validates button attributes and modal skip flags, rejects duplicate body states, compiles Python, and checks stylesheet structure. The CSS regression deliberately removes the `:root` closing brace and verifies rejection of the defect from the previous packs. `VALIDATION.json` records results.

The optional browser check requires installed Playwright Chromium and tests computed icon sizes, status-bar layout and modal bounds at 320, 390 and 1366 pixel widths. It creates no previews or screenshots. Browser visual verification was not possible in the build environment, where Chromium is unavailable. Theme contrast is delegated to your accessible palette generator; its output should be validated with your usual WCAG checks.
