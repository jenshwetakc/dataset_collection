# Udemy-style annotated simulation

20 populated page types and 120 deterministic page/state combinations. This is a synthetic UI dataset, not an official Udemy product or a live commerce integration. Course titles, people, reviews, statistics, offers, receipts, and prices are fictional or illustrative.

## Files and integration

Each page has its own `templates/<page>.html` entry, with shared presentation partials, local vector artwork, generators, and a thin runner. No `common_renderer`, generated preview, screenshot, or replacement shared extractor is included. Templates use the existing Jinja interface: `app_data`, `theme`, and `system`.

Install this folder as `social_media/udemy_simulator` alongside your existing `social_media/common` package. Install `requirements.txt` and your existing Playwright browser, then run:

```bash
python -m social_media.udemy_simulator.renderers.runner --page all --theme reference --samples 1 --no-visualizations
python -m social_media.udemy_simulator.renderers.runner --page player --states playing paused transcript --viewports small_mobile laptop --no-visualizations
```

The runner uses your existing `all_common.render_page`, media assets, palette, system, and viewport utilities. Both big-components and small-elements profiles are requested. Popup scenarios use the top scroll position and suppress background annotations; regular pages request multiple scroll positions. Optional course thumbnails can be placed under `ASSETS_ROOT/udemy/courses`; bundled original SVG illustrations are the offline fallback.

## Annotation rules

* Plain text controls annotate only `.button-content` text bounds.
* Plain icon-and-text controls annotate combined content as `button`, retaining the nested `icon`.
* Filled and outlined controls annotate their complete visible button surface.
* Icon-only wrappers explicitly use `data-annotate="false"`; their glyphs remain separately annotated. Glyph-specific SVG view boxes and dimensions minimize empty icon space, independently of target padding.
* Native checkbox, switch, slider, progress bar, input, search, card, section, image, video, badge, logo, tab, navigation, status bar, dialog, and bottom-sheet classes are included where applicable. Text paragraphs are content, not a newly invented annotation class.
* Popups annotate their container and visible classified descendants. Occluded background elements are deliberately skipped. Scrolled-off or clipped popup descendants are not expected to export as fully visible annotations.

## Coverage

Catalog discovery, category filtering, search/sorting, course details and reviews, personal learning, video playback/transcripts, notes, questions, wishlist, cart, simulated checkout, instructor profile, performance, course management, messages, notifications, purchase history, subscriptions, settings, and help. See `STATES.md` for the complete selected state matrix. This is broad scenario coverage rather than every feature of the real service.

Cookie settings, filter drawers, notifications, account/search/playback popovers, previews, gifts, sharing, review forms, confirmation/error/success dialogs, file selection, billing, coupon, password, messaging, refunds, and more are represented. Multiple advertisements are visibly labeled samples. Three open browser tabs are simulated inside the page; no external browser session is required. Footer branding, App Store/Google Play badges and logos, and social icons are annotated separately.

The templates are deterministic screenshot scenarios. The runner selects states; controls do not make live requests, process payments, upload files, or navigate to real accounts. Page states are intentionally selected before rendering, not an interactive application.

## Verification

`tests/run_checks.py` validates all states under both themes, five system-bar variants, and 16 viewport sizes in Chromium. `tests/shared_annotations.py` checks actual extraction against your shared extractor, popup visibility/background isolation, and footer logos. JSON reports contain actual run results. Screenshots used for internal inspection are not distributed.

```bash
python tests/run_checks.py --browser-executable /path/to/chromium --output VALIDATION.json
python tests/shared_annotations.py --extractor-root /path/containing/social_media --all-popups --browser-executable /path/to/chromium --output SHARED_VALIDATION.json
```

Reference workflow terminology: [Organizing courses with lists](https://support.udemy.com/hc/en-us/articles/230381388-Organizing-Your-Udemy-Courses-With-Lists), [Wishlist](https://support.udemy.com/hc/en-us/articles/229603748-Add-a-course-to-your-wishlist). Layouts and artwork are original approximations, with local assets and no external image dependencies.
