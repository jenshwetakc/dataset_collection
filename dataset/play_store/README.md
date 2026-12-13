# Google Play synthetic UI — revised pack

20 page entries and 140 existing state names. The entry templates share `page.html`, a common shell, reusable layouts and annotation macros. Your configuration (one sample, small_mobile + ultrawide), absolute runner imports, app-logo labels and removal of the header navigation container label are preserved. No common renderer or preview is included.

## Run
Place `play_store/` inside your existing `social_media/` package. Install `Faker` in that environment along with your existing dependencies.

```bash
python -m social_media.play_store --pages all --samples 1 --viewports small_mobile ultrawide
python -m social_media.play_store --pages app_detail reviews --samples 2 --viewports standard_iphone laptop
```

One sample generates every selected state. More samples repeat the full state sweep with new seeded content. All states of each page share its output folder. `config.py` controls the number of samples, viewports, four workers, annotation profiles, theme and scroll positions. `COMMON_RENDERER_MODULE` points to your existing `social_media.common.all_common`.

## What changed

- Bundled 72 real app icons and screenshots for 12 applications from official Google Play listing pages, with provenance in `assets/catalog.json`. Images and the Material Symbols font are embedded as data URIs during Jinja rendering; no image/font network request is needed during capture.
- A Play-style device selector, prominent featured artwork, compact recommendation lists, ranked results, promotional sections, and less box-heavy typography and spacing.
- App detail pages use the selected app’s own screenshots, developer information, install state, app-support sidebar, data safety, ratings histogram, reviewer avatars, per-star annotations, review filters, helpful votes and developer replies.
- Seeded Faker generates reviewer names, account details, review dates and varied review text. App names and artwork come from the bundled catalog. Ratings, download counts, versions, prices, reviews and safety statements are synthetic scenario data; do not treat them as factual claims about those apps.
- Human-readable popup titles replace internal state keys. Notification rows no longer add redundant `card` annotations inside the dialog. Background annotations are skipped while a modal is open; status chrome is inside that skipped shell. The pointer moves to an unannotated overlay corner during a modal. Redundant fixed notification toasts were replaced by inline state messages so they do not cover annotated application content.
- Dialog header/footer remain outside the scrollable body. Dialog screenshots use the selected app’s own gallery. Settings expands the selected category rather than repeating every control in every state.

## Annotation rules and semantics

Text-only controls label the compact text span; icon + text labels the compact combined span and keeps the icon. Filled/outlined controls label the visible button. Icon-only wrappers never get a button annotation, including whitespace-only labels. Icons use compact fixed boxes.

Every annotated element has a static semantic seed. At document initialization, `semantics.js` assigns a unique ID of the form:

```
apps/notifications_open/popup/icon/dialog_close_icon/01
app_detail/overview/ratings_reviews/review_000/icon/star_0/01
```

The components are page/state, optional region scopes, annotation class, descriptive seed and repeat index. The same final semantic value is available to your common renderer’s JSON extraction. Repeated copies of an app in different collections have different collection scopes.

In a browser console:

```javascript
window.playStoreAnnotationDebug()
```

This returns class, semantic, parent ID, raw bounds, viewport-clipped bounds, skip status, visibility and duplicate IDs. This debug visibility flag checks viewport/styles/skip state; it does not replace your common renderer’s point-based occlusion test.

Or export JSON using your local Chromium installation:

```bash
python -m social_media.play_store.debug --page apps --state notifications_open --viewport small_mobile --output play_store_popup_debug.json
```

The long right scrollbar tracks real window position, updates its thumb size and displays the scroll percentage. Popup bodies have their own native scrollbar; your shared renderer still captures their initial position because it scrolls the window, not dialog bodies.

## Local image overrides

`ASSETS_DIR` and `--assets-dir` are supported. Put replacements under package-specific subdirectories, e.g. `/my-assets/com.spotify.music/*.webp`. These files replace that app’s screenshot gallery. Avoid mixing unrelated icons/screenshots in one flat folder.

## Validation and limits

`validation.json` records actual checks. All 140 states are rendered with StrictUndefined; embedded raster assets are decoded; Python and JavaScript syntax and annotation markup are checked. Browser geometry validation was attempted but Chromium launch is blocked by this execution environment. Popup bounds/overlaps and pixel appearance still require a capture with your existing renderer.

Optional markup tests:

```bash
pip install -r social_media/play_store/requirements-dev.txt
python social_media/play_store/tests/validate_templates.py
```

The UI is a synthetic web interpretation, not a pixel-perfect replica or a connected Google Play client. Some secondary account, library and commerce states use shared example content. Book-related states remain illustrative and use the shared media catalog. Downloads, payments, reviews and account actions are screenshot scenarios. Bundled artwork belongs to its respective owners; source URLs and retrieval context are retained for research attribution.
