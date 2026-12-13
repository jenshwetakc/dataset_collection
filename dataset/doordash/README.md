# DoorDash GUI dataset source

Fourteen researched page layouts with a workflow-specific state matrix. See `STATES.md`, `RESEARCH.md` and the actual validation reports. No preview output or common renderer is included.

## Integration

Place this directory at `social_media/doordash_simulator` beside your existing `social_media/common`. Install `requirements.txt` and your project's usual renderer dependencies. The runner imports your existing renderer, viewport and system generator; it never includes replacements for them.

```bash
python -m social_media.doordash_simulator.renderers.runner --page all --samples 1
python -m social_media.doordash_simulator.renderers.runner --page store_menu --states delivery pickup cart_open category_scrolled --viewports laptop
python -m social_media.doordash_simulator.renderers.runner --page store_reviews --states reviews_scrolled --seed 42 --samples 5
```

Every page has its own Jinja `.html` entry template. They use the project's `app_data`, `theme`, and `system` context convention. There was no `.we` schema in the supplied workspace, so these are renderable HTML/Jinja source templates rather than files renamed to an unspecified format.

## Faker and state variation

`Faker('en_US')` with `seed_instance(seed)` generates names, merchants, cities, street addresses, group members and fictional contact details. A local RNG with the same seed produces ratings, prices, timing, review variations and promotions. Cuisine-specific item vocabularies keep generated food text coherent. Interface labels remain stable. The same seed/page produces identical records. Pin the Faker version to reproduce text across installations; validation used Faker 40.54.0.

States change actual option selection, quantities, result sorting, grocery aisle ordering, payment responsibility, group participants, delivery speed/total, tracking progress, and popup contents. There is no generic state-selector toolbar embedded in the application.

## Browser and scroll fixtures

Four Google Chrome tabs are simulated as part of the HTML; DoorDash is active in the **second tab**. This does not open authenticated real browser tabs. The browser strip is excluded from app annotations. Narrow viewports preserve the second tab.

The explicit right-edge page thumb reflects document position and supports pointer drag, track clicks, Arrow keys, Page Up/Down and Home/End. Store-menu category-scrolled captures start at 35%. Reviews have a separate native scrollbar (`scrollbar-width:thin`), with the review-scrolled state initialized at 48%. Product options also scroll independently; expanded instructions begin at the bottom. These nested scroll regions use `section`, with the right-side page thumb using `slider`. The runner measures an additional document capture position for review/item panels, keeping them below the Chrome strip even on small screens.

The cursor is an annotated SVG icon. Notification toasts are included in relevant states. Assets are embedded as data URIs, so rendered pages have no network dependency.

## Annotation rules

- Text-only plain buttons annotate the inner text span bounds.
- Plain icon-and-text controls annotate the combined content as `button`, with a separate fitted `icon`.
- Filled, outlined and visibly filled soft controls annotate the entire visible button.
- Icon-only wrappers use `data-annotate="false"`, have no `data-class`, and retain fitted SVG icon annotations. Some wrappers deliberately have larger hit targets; icon bounds stay tight.
- Popups annotate dialog, section, text, controls, icons, inputs, checkbox/radio controls, switches, avatars, messages and timestamps as applicable. Only classes actually visible in the popup are used; irrelevant classes such as video are not fabricated.
- Underlying app annotations are skipped while a popup is displayed, including the cookie banner. Popup labels remain eligible under the supplied shared extractor. Offscreen popup content requires internal scrolling to become eligible.
- Advertisements annotate their card, label, copy and CTA. Standard images, cards, navigation, selections, rating bars and map regions have appropriate registered classes.

Controls are fixtures for screenshot-state generation, not a functional ordering system. Popup dismissal, native form controls and scrollbar interactions work locally. No payment, messaging, sign-in or ordering operation reaches a service.

## Verification

```bash
python tests/validate.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/extractor_check.py --browser /path/to/chromium
```

`VALIDATION.json` records browser rendering across desktop/mobile and light/dark fixtures. `EXTRACTOR_VALIDATION.json` records representative extraction using the shared extractor supplied in this project. These checks verify rendering, visibility, geometry and scrolling; they are not pixel comparisons to the live application.
