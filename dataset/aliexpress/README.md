# AliExpress-style annotated shopping scenarios

20 page templates × 7 states = 140 scenarios. Each page has three normal variants, a scrolled state, and three popup states. There are 41 distinct popup types. This is an original offline approximation for GUI screenshot datasets, not an official shopping app. People, products, reviews, stores, prices, delivery estimates, promotions, payments and orders are fictional.

## Package and integration

Each page has a Jinja entry point in `templates/`. Included are shared presentation partials, generator, local font/license, original SVG product illustrations, thin runner, tests and validation reports. No previews, screenshots, capture output, or common renderer are included.

Place the directory at `social_media/aliexpress_simulator` beside your existing `social_media/common`. Install `requirements.txt` and your Playwright browser. The runner calls your existing `all_common.render_page`, system, palette, media-root and viewport utilities.

```bash
python -m social_media.aliexpress_simulator.renderers.runner --page all --samples 1 --workers 4 --no-visualizations
python -m social_media.aliexpress_simulator.renderers.runner --page reviews --states all with_photos selected scrolled review_dialog --viewports small_mobile laptop --no-visualizations
python -m social_media.aliexpress_simulator.renderers.runner --page all --samples 3 --theme dark --assets-dir /path/to/assets/aliexpress --no-visualizations
```

The default selects all states for each page and sample. More samples retain the complete state sweep. The asset root accepts optional product photographs in `products/` (PNG, JPG, JPEG, WebP); the offline fallback is original vector product artwork.

## Browser, scrollbars and review feed

Nine open Google Chrome tabs are simulated. AliExpress is active in the eighth tab; the strip keeps it in view on narrow widths and resize. These are HTML browser-chrome fixtures, not real authenticated Chrome tabs.

The right edge has a native-style page scrollbar with an annotated slider thumb. Its size and position follow actual document dimensions and scroll. It supports dragging, track clicks, Arrow keys, Page Up/Down, Home and End. It is implemented explicitly so it remains visible in headless captures.

The review page has a separate scrollable feed with its own right-side slider. You can scroll the feed or drag its thumb independently of the page. The `scrolled` review scenario starts at 45% of the review feed and aligns the feed below Chrome. The runner measures that anchor per viewport and supplies the corresponding percentage to the existing shared renderer, preserving the review view after the renderer sets document scroll. No common capture code is replaced.

Other scrolled states use 46% document scroll. Ordinary scenes request [0,25,50,75,100] captures; popups request the top. The standalone HTML initialization resets non-scrolled states to the top.

A simulated SVG mouse pointer is labeled `icon`. Pointer positions vary for ordinary, selected and popup scenes. Selected product variants, saved items, checked cart items, addresses and review cards, plus notification cards/toasts, provide additional state diversity.

## Coverage

Discovery, search/filter/sort, categories, product variants/specifications/gallery, customer reviews, storefront, deals, cart, checkout, orders, order details, tracking, wishlist/collections, seller messages, account preferences/security, addresses, coupons, returns/refunds, notifications and buyer help. See `STATES.md`. This represents selected diverse shopping workflows rather than every real AliExpress feature.

Every page includes at least two advertisements labeled as samples. Footer logo bounds use an inline fitted wordmark, with separately annotated App Store/Google Play badges and logos.

The pages are deterministic screenshot scenarios. They do not submit real purchases, change live orders, send messages, process payments or upload files.

## Annotation contract

- Plain text buttons label only the inner text bounds, excluding hit-target padding.
- Plain icon-and-text buttons label combined content as `button`, retaining the separate icon.
- Filled and outlined controls label the full visible button surface.
- Icon-only wrappers explicitly use `data-annotate="false"`; the fitted SVG glyph remains annotated.
- Every review star is a separate icon. Product images, avatars, badges, forms, checkboxes, switches, progress bars, sliders, cards, sections, tabs, selected indicators, bars, dialogs and bottom sheets use registered classes.
- Popup overlays/containers use `data-occluder="false"`. The status bar is skipped. Modal/menu backgrounds are skipped; nonmodal cookie banners retain eligible background annotations.
- Tall popup content scrolls internally while keeping the header and close glyph reachable. Offscreen or clipped content remains subject to your shared visibility rules.
- Explicit page/review scrollbar thumbs use the existing `slider` class; their tracks use `section`.

## Verification

`tests/validate.py` renders every state in both reference themes at seven viewport sizes. Checks cover document/popup bounds, button rules, icon aspect ratios, registered labels, active eighth tab, pointer and ads.

`tests/extractor_check.py` checks representative exports through your shared extractor, including cookie controls, popup icons, product variants and the fitted footer logo. `tests/scroll_pointer_check.py` checks page and review positions, keyboard scroll behavior, capture alignment, slider extraction and pointer bounds.

```bash
python tests/validate.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/extractor_check.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/scroll_pointer_check.py --browser /path/to/chromium
```

JSON reports contain actual checks. Tests use Chromium and a deterministic macOS-style system-bar fixture. They do not prove pixel identity with real AliExpress or exhaustive correctness of every bounding box. Inspection screenshots are not distributed.

Workflow references: [AliExpress shopping overview](https://seller.alibaba.com/businessblogs/what-is-aliexpress-and-how-does-it-work-px00296d2), [Buyer Help Center](https://helpcenter.aliexpress.com/s/BuyerHelp).
