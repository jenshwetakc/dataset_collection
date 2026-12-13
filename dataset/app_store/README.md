# App Store simulator

17 App Store-specific page types and 119 states, with bundled Apple-listing imagery, responsive layouts, light/dark semantic palettes, dynamic Faker content, annotation semantics and scroll indicators.

No common renderer or preview is included. `RESEARCH.md` describes the official sources and their relationship to each layout. `page_states.json` lists all states.

## Install and run

Copy `app_store/` into your existing `social_media/` package. Your existing `common.classes`, `common.palette_generator`, `common.dynamic_system_generator`, `common.viewport` and shared renderer remain dependencies.

```bash
pip install -r social_media/app_store/requirements.txt
python -m social_media.app_store --pages all --samples 1 --viewports small_mobile standard_iphone laptop
python -m social_media.app_store --pages product ratings_reviews --samples 2 --viewports all
python -m social_media.app_store --pages search --states results no_results --samples 1 --viewports small_mobile
```

`config.py` centralizes samples, pages, states, viewports, four workers, annotation profiles, theme, Apple-style accent seed, image overrides and scroll percentages. One sample renders ALL selected states. More samples repeat the complete state sweep with different seeded text. Each page keeps its states together in one output directory with state-specific filenames.

Set `COMMON_RENDERER_MODULE` if your shared renderer has a different module path. The runner uses your existing `render_page()` interface unchanged. It generates each sample/page's data once, then applies each state and renders viewports with bounded concurrency.

## Page families

- Today: layered editorial feature cards, daily picks, collections and event coverage.
- Games and Apps: curated rails, compact app lists, category choices and charts.
- Arcade: premium game montage, subscription states, no ads or IAP labels.
- Search: discovery, suggestions, result screenshots, filters, ads and empty results.
- Product: GET/OPEN/UPDATE/preorder/loading states, previews, what's new, ratings, privacy and information.
- Ratings & Reviews: helpful/recent/critical/rating filters, developer replies, review composer and report actions.
- Privacy: tracking, linked/unlinked categories and expanded data explanations.
- Editorial, events, developer pages, top charts and curated collections have distinct layouts.
- Account, updates, Your Apps and subscriptions use grouped settings, histories, cloud redownload controls and plan management.

The page-entry templates inherit one shared `page.html`. Macros implement app rows, GET actions, review stars, artwork cards and button labeling once; page-specific layouts compose those components.

## Images and Faker

All required images and the icon font are bundled and embedded as data URIs. No image or font network access is required during capture. App icons and screenshots come from Apple listing metadata, not Google Play. Source URLs are retained in the asset manifests.

Faker generates account names/emails, family names, usernames, reviews, dates, order IDs and editorial text. Seeds depend on page and sample index, so rerunning the same sample is reproducible. Different samples vary the text and scenario values.

For screenshot overrides, pass `--assets-dir /my/images` and use subfolders named by Apple app ID, e.g. `/my/images/570060128/*.webp`. Images from that folder replace only that app's screenshot gallery. A flat mixed image directory is intentionally not applied to unrelated apps.

## Button annotation rules

- Text-only: the compact text-content span is `button`.
- Icon + text, without fill/outline: the compact combined span is `button`, and the icon remains `icon`.
- Filled/outlined/GET: the whole visible button is `button`.
- Icon-only: wrapper has no button label; calls use `annotate=false`, while the compact icon is retained.
- Whitespace-only labels count as icon-only. Icons use small fixed boxes.

Native checkboxes, radio indicators, switches and progress rings use explicit classes from your shared registry. App icons are `logo`, screenshots and editorial art are `image`.

## Popup and pointer behavior

Modal/sheet states skip the underlying application, including system chrome and bottom navigation. Dialog/backdrop occluder flags are false. The header, scrollable body and footer are separate flex regions so the footer stays accessible on short viewports. Notification rows do not add redundant nested card labels.

The mouse pointer is an annotated HTML box containing an unannotated SVG. The outer box receives hit tests, while the SVG has `pointer-events:none`; this supports the existing renderer's `elementFromPoint` visibility check. During a popup it moves to the top-left backdrop corner outside dialog controls, and remains outside skipped ancestors.

Normal mobile bottom navigation uses `data-occluder=true` because it covers the document. During popups, its entire ancestor application is skipped. The long right scrollbar thumb and percent use actual window scroll values. Sheets have a separate thumb tied to their own body scroll. Screenshot galleries have horizontal scrolling.

The shared renderer scrolls the outer window only. Modal captures therefore use [0]; dialog-body and horizontal-gallery scrolling are available for manual inspection but are not swept automatically by that renderer. Fixed pointer/scrollbar positions change across the normal 0/25/50/75/100 window captures.

## Semantics and debugging

Each labeled element has a static descriptive seed. At initialization `scene.js` scopes it into a unique ID such as:

```
product/get/product_intro/logo/product_icon/01
ratings_reviews/most_helpful/reviews/review_000/icon/rating_star_0/01
updates/notifications_sheet/popup/notice_1/icon/notice_icon/01
```

The final semantic value is available to your existing annotation JSON extractor. Reusable fragments use region scopes and repeat indices to avoid duplicate IDs.

```javascript
window.appStoreAnnotationDebug()
```

This exposes class, semantic ID, parent, raw CSS bounds, hidden/skip state and duplicate IDs. `window.appStoreSceneReady` must be true before capture. The debug helper does not replace your common renderer's occlusion and clipping logic.

Export a debug JSON locally:

```bash
python -m social_media.app_store.debug --page product --state screenshots_sheet --viewport small_mobile --output app_store_debug.json
```

## Validation

```bash
pip install -r social_media/app_store/requirements-dev.txt
python social_media/app_store/tests/validate_templates.py
```

All 119 states are checked with StrictUndefined, plus Python/JavaScript syntax, asset decoding, Faker reproducibility, icon-only wrappers, semantic seeds, modal skip markup, Arcade's no-ad policy and multiple labeled search ads.

Chromium launch was blocked in the build environment, so actual browser geometry, screenshots and integration with your external common renderer are not claimed as verified. `validation.json` records that limitation. No generated preview or screenshot is packaged.

Synthetic statistics, account details, prices, plans, reviews and privacy statements are illustrative and must not be read as current facts about a real app. See asset attribution and scope in `RESEARCH.md`.
