# Bing synthetic UI templates

Ten distinct Jinja page templates with forty named states. Includes data generation, a batch-renderer adapter, offline icons, and validation checks. No preview files or screenshots are bundled.

This simulates Microsoft Bing webpages in a browser, rather than inventing a separate Bing browser application or copying Microsoft Edge's browser chrome. The supplied common system generator provides platform chrome. The search controls, navigation, and dialogs are static scenario templates; they do not connect to Bing, play actual videos, submit information, or change real account settings.

## Pages and states

| Page | States |
|---|---|
| home | discover, suggestions, rewards, location_dialog |
| web | standard, answer_expanded, no_results, feedback_dialog |
| images | grid, filtered, empty, image_dialog |
| videos | grid, shorts, filtered, video_dialog |
| news | top_stories, technology, local, newsletter_dialog |
| shopping | products, deals, compare, product_dialog |
| maps | places, directions, place_details, share_dialog |
| weather | forecast, hourly, air_quality, location_dialog |
| saved | collections, collection_detail, empty, collection_dialog |
| settings | general, privacy, history, clear_history_dialog |

## Dense layouts

Web results combine sponsored results, an answer card, organic snippets, sitelinks, related questions, a knowledge panel, related searches, and a sponsored/trending rail. Home includes discover cards, a weather/market/sports ticker, trends, and ads. News includes stories, followable topics, and a daily briefing. Shopping includes product grids, filters, comparison, and sponsored content. Images and videos use populated grids and related content. Maps and weather include details and secondary information. Saved items include populated collections. Ads are labeled as sponsored sample advertisements.

Secondary panels stack on mobile; navigation and topic strips scroll within their containers. Product comparison intentionally scrolls within the table container on compact screens. Wide screens use capped readable layouts; page content is not stretched into unreadable lines merely to occupy every pixel.

## Install beside your common modules

Place the folder at `social_media/bing_simulator/` beside `social_media/common/`.

Required common interfaces:

* `media_generator.ASSETS_ROOT`, `get_image_files`, `image_to_data_uri`
* `palette_generator.generate_accessible_theme`
* `dynamic_system_generator.generate_system_data`
* `viewport.get_viewports_by_names`
* `all_common.render_page`

If your renderer lives elsewhere, update the import in `renderers/common_renderer.py`. If your project root is named `system`, change the `social_media` imports consistently to your package name.

Install `jinja2`, `playwright`, and `beautifulsoup4` (checks only), then run `python -m playwright install chromium`.

```bash
python -m social_media.bing_simulator.renderers.runner --page web --states standard answer_expanded no_results feedback_dialog --samples 1
python -m social_media.bing_simulator.renderers.runner --page all --viewports small_mobile standard_iphone tablet_portrait laptop ultrawide
python -m social_media.bing_simulator.renderers.runner --page images --theme random --workers 4
```

The default theme is the reference light palette. `--theme light`, `dark`, or `random` uses your common accessible theme generator. All sixteen configured viewports are selected by default. Profiles are `big_components` and `small_elements`. Dialog states capture at scroll zero; other states capture at 0/25/50/75/100 percent. Samples run with bounded worker concurrency. All states of each page share its output folder with different filenames. `--no-visualizations` disables annotation visualizations; `--full-page` adds full-page capture. Screenshots are generated only when you run the renderer.

## Annotation contract

`btn()` in `templates/macros.html` defaults to `annotate=true`.

* Plain text: the text content span is annotated as `button`; wrapper padding is excluded.
* Plain icon plus text: one combined content span is annotated as `button`; the nested glyph remains a separate `icon`.
* Filled or outlined: the whole visible button is annotated; the glyph remains an `icon`.
* Icon only: wrapper explicitly uses `data-annotate="false"` and has no `data-class`; the glyph is still an `icon`.

The icon wrapper is never ancestor-skipped, because doing so would remove its icon. Tabs use `tab`; text is contained in annotated cards/sections rather than assigned an invented text class. Images, inputs, checkboxes, badges, logos, map, and dialogs use your shared class taxonomy. The background and system chrome are skipped while a dialog is visible. Only the dialog panel is declared an occluder; its children remain discoverable even at large viewports.

## Media and data

The Material Symbols font is embedded locally; its license is included. Optional images are read from `ASSETS_ROOT/bing/` using your common media generator. Without assets, embedded native SVG illustrations provide an offline fallback. These illustrations are not real Bing search images or product photographs. All headlines, domains, review counts, ads, prices, weather values, and places are illustrative. The map is schematic and not suitable for navigation. Add suitable photographs to your asset directory for photographic fidelity. This is a Bing-inspired simulation, not a pixel-exact current authenticated Bing screen.

## Validation

```bash
python bing_simulator/tests/run_checks.py --templates-only
python bing_simulator/tests/run_checks.py
# Optional installed Chromium binary:
python bing_simulator/tests/run_checks.py --browser-executable /path/to/chromium
```

The test strictly renders forty states in two themes and five system styles (400 renders), then checks all sixteen viewports (1,280 browser layout combinations). Checks include document overflow, main container and card alignment, glyph availability, content bounds without padding, and absence of duplicate icon-only wrapper labels. When common system modules are unavailable, tests use a minimal synthetic system bar. The source also passed Python 3.11 syntax parsing. See `VALIDATION.json` for recorded results.

## Design references

* https://www.bing.com/
* https://support.microsoft.com/en-us/bing/how-bing-delivers-search-results
* https://support.microsoft.com/en-us/bing/save-search-results-with-bing
* https://support.microsoft.com/en-us/bing/microsoft-bing-help

Microsoft's documented answer boxes, knowledge sidebars, saved results, and search verticals inform the structure. Ads and auxiliary panels were added to make the generated dataset denser, as requested.

Additional tests against your supplied common annotation extractor verified exported content/visible button bounds, separate glyph labels, and dialog background exclusion at 320px and 3840px. `tests/shared_annotations.py` reproduces these checks after installation alongside the common modules.
