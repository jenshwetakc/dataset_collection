# Disney+ synthetic UI simulator

Ten distinct page templates with four visual states each: 40 states. Includes a generator, async Playwright driver for your shared annotation pipeline, reusable button/media widgets, a bundled Material Symbols font, and validation scripts. No preview HTML or preview gallery is included.

## Install and run

Copy `disneyplus_simulator/` into your existing `social_media/` package next to `common/`. Reuse your supplied `all_common`, `classes`, `viewport`, `palette_generator`, `wcag`, `dynamic_system_generator`, and `media_generator` modules. They are not bundled or replaced. If your root package is named `system`, change the `social_media` imports in the generator, renderers, and optional test import accordingly.

```bash
pip install playwright jinja2 pillow beautifulsoup4
playwright install chromium
python -m social_media.disneyplus_simulator.renderers.runner --samples 1
python -m social_media.disneyplus_simulator.renderers.runner --page player --states playing paused audio_dialog --viewports small_mobile mobile_landscape laptop
python social_media/disneyplus_simulator/renderers/runner.py --page watchlist --samples 20 --theme random
python social_media/disneyplus_simulator/tests/run_checks.py
python social_media/disneyplus_simulator/tests/check_shared_extractor.py
```

Defaults: all pages and states, all 16 common viewports, one sample, four workers, reference dark theme, viewport capture, and saved visualizations. `--theme light|dark|random` uses your accessible palette generator; `--theme reference` uses the dark streaming palette. Both reference dark/light palettes are available with `reference_theme()` and covered by the tests. `--full-page` and `--no-visualizations` are supported.

All states of a page share `output/<page>/`, with state-specific filenames. Both `big_components` and `small_elements` profiles are requested. Normal pages request document scroll positions 0/25/50/75/100; modal states capture 0. The shared renderer handles clipping, visibility/occlusion, duplicate scroll suppression, DPR scaling, profile IDs, YOLO labels, and overlays. The full-screen player remains viewport-sized.

## Templates and states

| Template | States |
|---|---|
| home.html | featured, junior, continue_watching, profile_menu |
| search.html | discover, results, empty, filter_dialog |
| details.html | overview, episodes, extras, trailer_dialog |
| brand.html | featured, movies, series, collection_dialog |
| watchlist.html | populated, editing, empty, remove_dialog |
| downloads.html | downloaded, downloading, offline, delete_dialog |
| player.html | playing, paused, audio_dialog, up_next |
| profiles.html | chooser, editing, edit_profile, pin_dialog |
| account.html | overview, subscription, devices, signout_dialog |
| settings.html | playback, accessibility, parental, rating_dialog |

Each template has its own page content, extending the streaming shell. Featured heroes, title grids, brand hubs, episode rows, downloads, profile selection, account sections, and the full-screen player use different layouts. Audio/subtitle and content-rating choices use selection buttons with an explicit check icon; they are not mislabeled as native checkboxes. Profile PIN entry uses four separately annotated fields.

Downloads are a mobile-app feature. `adapt_to_viewport()` shows download states on mobile/mobile-landscape/tablet/foldable categories and a supported-mobile-device explanation on laptop/desktop/ultrawide. It suppresses the download-delete dialog on unsupported desktop categories. The templates therefore does not imply a browser download feature.

## Button bounds and other annotations

The button macro has `annotate=true` by default. `ib(glyph,key)` explicitly calls the macro with `annotate=false`.

```jinja2
{{ btn('Alex', '', 'profile_name') }}
{{ btn('Home', 'home', 'home_nav') }}
{{ btn('Play', 'play_arrow', 'play', kind='filled') }}
{{ btn('Trailer', 'movie', 'trailer', kind='outline') }}
{{ btn('', 'close', 'close_dialog', annotate=false) }}
```

| Visible control | Annotated target |
|---|---|
| Plain text | Inner text content; wrapper padding and unused width excluded |
| Plain icon + text | Combined icon-and-text content span; separate icon label retained |
| Filled / outlined | Full visible button, including padding and border; icon label retained |
| Icon only | Icon span only; button wrapper and inner content have no button class |

Plain buttons annotate a zero-padding inline-flex content span. Filled/outlined buttons annotate the outer button. Icon-only wrappers omit `data-class` rather than using an ancestor skip attribute, so their icon descendants remain labeled. `data-annotate="false"` is descriptive; the effective exclusion is the omitted class.

The tablet header switches to separate icon-only controls instead of hiding the text inside an annotated icon-and-text button. The mobile navigation uses visible icon-and-text controls with content bounds. Avatar hit targets carry an avatar label on the visible avatar without an extra button wrapper label.

Transparent hero shading does not intercept hit testing. The hero copy allows hit testing through its empty area while its annotated controls remain interactive, preserving the visible artwork annotation in your extractor.

Every Material control icon has an explicit icon class: navigation, title actions, row menus, editing, playback/volume/subtitles/fullscreen, confirmation marks, and dialog controls. Native checkboxes are checkbox controls with the checkmark inside their annotated control. Native switches are labeled switch; seek and volume controls are sliders. The seek element's bounds include its thumb, rather than covering only the thin track. Progress bars, tabs, selection dots, avatars, images, logos, cards, sections, app bars, navigation, and video regions use the supplied classes.

Modal states skip all background content and system chrome. Dialog controls remain outside the skipped shell and are eligible. Plain body text and decorative illustration paths do not receive invented classes. Exported classes still depend on your supplied profile mappings.

## Artwork assets

Optional real images use your common `get_image_files()` and `image_to_data_uri()` helpers. Add your own media under the shared `ASSETS_ROOT`:

```
assets/disneyplus/posters/
assets/disneyplus/banners/
assets/disneyplus/avatars/
```

The generator reuses encoded images within a sample. If a pool is absent, original vector landscape artwork and initial avatars are used. The fictional catalog is synthetic, so random pool assignment does not imply real Disney catalog metadata. Replace the catalog/media association if you need exact title-to-art matching. The logo and brand wordmarks are typographic approximations. No copyrighted film artwork or actual video is bundled. Player/trailer states show illustrative still frames; they do not stream video.

## Layout and validation

Title grids adapt from five/six columns to four, three, then two columns. Hero copy and detail panels stack on smaller screens. Profile grids become two columns; episode/download rows reduce their artwork width and move actions when needed. Settings navigation wraps above the settings panel. Player controls adapt for compact and short landscape viewports. Dialogs constrain their size and scroll internally.

Validation results are included in `VALIDATION.json`:

- 400 strict template/state/theme/platform renders passed using your supplied system generator.
- 1,280 Chromium layout checks passed: 40 states × both reference themes × all 16 viewports, including viewport-adapted downloads.
- Checks cover horizontal overflow, page/grid/dialog bounds, content width/padding, icon-only wrapper duplication (including responsive controls), font loading, unknown icon ligatures, native control labels, and modal exclusion.
- Representative desktop/compact home, compact player/profile, landscape audio dialog, and tablet episode layouts were visually inspected. Internal screenshots are not bundled.
- Shared-extractor checks verified plain content bounds, outlined/filled button bounds, icon retention without duplicate wrapper labels, compact navigation, seek-thumb coverage, and dialog background exclusion. Sample visible-annotation counts: desktop home 54, tablet home 56, compact home 31, compact player 18, compact audio dialog 12.

Tests render in memory and do not create previews. Use `tests/run_checks.py --templates-only` for structural checks, or `--browser-executable /path/to/chromium` for a custom browser. The tests use your common system generator when present, otherwise a minimal standalone fixture. Random palettes, your own artwork, and changes to your shared renderer should be checked in your project.

This is a reference-informed synthetic simulation, not a pixel-exact production replica. Buttons do not change real accounts, process payments, download content, or play video. Feature availability and layouts vary by region, subscription, and device; this package models common patterns for dataset generation.

References: [Disney+ downloads help](https://help.disneyplus.com/article/disneyplus-en-mt-downloads), [profiles help](https://help.disneyplus.com/en-GB/article/disneyplus-en-id-profiles), [Watchlist help](https://help.disneyplus.com/en-GB/article/disneyplus-en-lc-managing-watchlist), and [parental controls](https://www.disneyplus.com/explore/articles/parental-controls-guide-disney-plus). The Material Symbols license is included in `assets/FONT_LICENSE.txt`.
