# CarGurus synthetic page templates

Ten Jinja page templates, forty explicit states, a generator, and a batch-renderer adapter for the supplied `social_media.common` pipeline. No preview files or screenshots are included. This is a synthetic design simulation, not a connected CarGurus application. Buttons show scenario controls; they do not navigate, submit real inquiries, or perform transactions. Inventory, dealerships, reviews, offers, and financing figures are illustrative.

## Pages and states

| Template | States |
|---|---|
| home | used, new, body_style, location_dialog |
| results | listings, map, empty, filter_dialog |
| details | overview, photos, history, contact_dialog |
| compare | two_cars, three_cars, empty, remove_dialog |
| saved_cars | populated, price_drops, empty, remove_dialog |
| saved_searches | populated, editing, empty, alert_dialog |
| sell_car | vehicle_details, condition, offer, vin_help_dialog |
| financing | calculator, prequalify, form_error, consent_dialog |
| dealer | overview, inventory, reviews, contact_dialog |
| research | reviews, article, buying_guides, newsletter_dialog |

## Integration

Place this folder at `social_media/cargurus_simulator/` beside your existing `social_media/common/`. The supplied shared modules must provide `media_generator`, `palette_generator`, `dynamic_system_generator`, `viewport`, and `all_common.render_page`. `renderers/common_renderer.py` is the single adapter to change if your common renderer has a different module path. Python dependencies: `jinja2`, `playwright`, `beautifulsoup4` (checks only); install Chromium with `python -m playwright install chromium`.

```bash
python -m social_media.cargurus_simulator.renderers.runner --page results --states listings map empty filter_dialog --samples 1
python -m social_media.cargurus_simulator.renderers.runner --page all --viewports small_mobile standard_iphone tablet_portrait laptop ultrawide
python -m social_media.cargurus_simulator.renderers.runner --help
```

The default reference theme uses the blue/red CarGurus-inspired identity and a light page. Shared accessible palettes can be selected with `--theme light`, `dark`, or `random`. All sixteen configured viewports are selected by default. Jobs run with bounded concurrency; dialogs capture at scroll zero and other states at 0/25/50/75/100 percent. Annotation profiles are `big_components` and `small_elements`. Rendering produces screenshots only when you choose to run the renderer; this deliverable contains templates only.

## Media and fidelity

An embedded, licensed Material Symbols font eliminates remote font dependencies. Optional real vehicle images are read from `ASSETS_ROOT/cargurus/vehicles` using the supplied media helper. Without these assets the generator embeds vector vehicle illustrations. These are generic illustrations, not accurate photographs of each make/model. Gallery slots repeat the selected image as placeholders. The map is a schematic, not geographic map data. Supply consistent vehicle-specific gallery imagery for photographic fidelity. The layout follows common CarGurus shopping flows; it is not a pixel-exact copy of an authenticated current screen.

## Annotation rules

`templates/macros.html` defaults `btn(..., annotate=true)`.

* Plain text: only `.button-content` is annotated as `button`; its bounds exclude wrapper padding.
* Plain icon plus text: the combined content span is a `button`, and the glyph remains a separate `icon`.
* Filled or outlined: the visible wrapper is the `button`, with `data-button-bounds="visible"`; the glyph remains an `icon`.
* Icon only: the wrapper has `data-annotate="false"` and no `data-class`; its glyph retains `data-class="icon"`. The wrapper is never ancestor-skipped.

Tabs use the supplied `tab` class. Images, cards, sections, inputs, checkboxes, badges, logos, map, dialogs, and system chrome carry shared taxonomy classes. Plain static copy is contained in its annotated section/card rather than assigned an invented text class. Dialog states skip background annotations; the dialog itself is the occluder, so its children remain discoverable. Comparison tables intentionally scroll inside their own container on narrow viewports.

## Verification

```bash
python cargurus_simulator/tests/run_checks.py --templates-only
python cargurus_simulator/tests/run_checks.py
```

The test renders all forty states in light and dark themes across five system styles (400 strict Jinja renders). Browser checks exercise all sixteen viewports (1,280 combinations), asserting no document overflow, container/card alignment, supported icon glyphs, and the four button annotation contracts. See `VALIDATION.json` for the recorded results. Tests fall back to a small synthetic system bar when the supplied common system module is unavailable. They do not constitute real backend or transaction tests.

## Design references

* https://www.cargurus.com/
* https://cargurus.helpscoutdocs.com/article/19-how-do-i-search-for-a-car
* https://partnercontent.cargurus.com/shop/auto-financing
* https://partnercontent.cargurus.com/shop/start-your-purchase-online

Used-car deal badges, dealer reviews, saved cars/searches, search filters, and payment exploration informed the template structure. New-car home listings omit used-car deal ratings.

Additional checks against your supplied shared annotation extractor verified content and visible button bounding boxes, independent icons, and modal background exclusion at 320px and 3840px widths.
