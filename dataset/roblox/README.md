# Roblox-style screenshot simulator

20 distinct page templates and 120 states: Home, Charts, Search, Experience Details, Marketplace, Item Details, Avatar, Profile, Connections, Communities, Community Details, Inventory, Messages, Notifications, Robux, Transactions, Settings, Creator Dashboard, Events and an in-experience screen. See STATES.md for the complete state index.

All experience names, players, communities, prices, metrics, messages and sponsor content are fictional. No preview files or common_renderer are included. No live gameplay, purchases, messages or publishing occur.

## Integration
Copy roblox_simulator/ into social_media/. The runner imports your existing social_media.common.all_common.render_page and your shared media, viewport, palette and system modules. If your renderer is in a different module, change that import only.

```bash
python -m social_media.roblox_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.roblox_simulator.renderers.runner --page experience --states about servers join_dialog --samples 2
python -m social_media.roblox_simulator.renderers.runner --page avatar --theme random --samples 3
```

Reference mode defaults to the dark Roblox-style palette. --theme light/dark/random uses your shared palette generator. Both big_components and small_elements profiles are requested. All states of one page share one output folder with different filenames. Popup captures use scroll position 0; regular pages use 0/25/50/75/100. --no-visualizations disables annotation overlays. HTML previews are not generated.

## Annotation rules
- btn(..., annotate=true) defaults to enabled. Plain text or icon+text controls annotate an unpadded inner content span, excluding hit-area padding. Icon+text controls keep the separate icon annotation.
- Filled and outlined controls label their entire visible button. Filled category chips explicitly use kind=outline, so their bounds include their background/border.
- ib(...) explicitly passes annotate=false. It emits no button label, while its independent icon remains labeled.
- SVG icons use cropped viewBoxes and matching aspect-ratio sizes. Large hit targets do not enlarge glyph annotations.
- Popup content is outside data-annotation-skip=true background containers. Cookie panels use bottom_sheet; drawers, popovers, dialogs and the paused menu use dialog. Their visible child controls, avatars, images, badges, cards, sliders, switches, inputs and checkbox controls retain their own labels.
- Browser and in-page tabs use tab; selected tab underlines use selection_indicator. Logo uses logo; system chrome uses status_bar/system_icon. Your existing shared class mapping determines exported IDs; it is not modified.
- Body text and headings are not separate text labels in the two component profiles.
- Date and file-selection UI is simulated using text fields and explicit annotated controls. Slider annotations include the visible track/thumb region; no browser-internal picker glyphs need separate labels.

## Assets and density
Optional images: ASSETS_ROOT/roblox/world/, ASSETS_ROOT/roblox/item/, ASSETS_ROOT/roblox/avatar/ with PNG/JPG/JPEG/WebP files. Missing assets use original offline SVG world, avatar and item illustrations. These are approximate artwork, not official Roblox assets or screenshots. UI elements remain separate DOM components.

Pages use populated grids, recommendations, connection panels, activity, community lists, tables and transaction examples. Multiple sample ads are included in content and sidebars for dataset diversity. These synthetic placements are not a reproduction of Roblox's advertising eligibility or rules. Browser tabs are drawn as synthetic chrome; no actual external tabs are opened.

## Validation
```bash
python roblox_simulator/tests/run_checks.py --templates-only --output roblox_simulator/VALIDATION.json
python roblox_simulator/tests/run_checks.py --browser-executable /path/to/chromium --output roblox_simulator/VALIDATION.json
python social_media/roblox_simulator/tests/shared_annotations.py --browser-executable /path/to/chromium --output shared_annotations.json
```

The template checks cover class labels, button contracts, annotated form controls and popup isolation. Browser checks cover all 120 states in both themes across 16 viewport dimensions, including document/card overflow, button content bounds and icon aspect ratios. Representative screens were visually inspected. Shared-extractor integration checks use the supplied extractor source snapshot; your subsequently edited extractor may behave differently. This is a responsive approximation, not pixel-perfect parity with Roblox. Exact executed results are in VALIDATION.json and SHARED_VALIDATION.json.

Official sources consulted 2026-10-19:
https://en.help.roblox.com/hc/en-us/articles/203313300-The-Marketplace
https://en.help.roblox.com/hc/en-us/articles/203313660-All-About-Profiles-Blurbs-and-Profile-Customization
https://create.roblox.com/docs/production/promotion/discovery
https://create.roblox.com/docs/marketplace

Build results: 1,200 template checks and 3,840 browser layout checks passed. Follow-up checks covered 768 revised layouts, 80 layouts using the supplied system generator, and 32 final pause-menu layouts. Six representative shared-extractor cases passed. Python 3.11 syntax and SVG icon aspect-ratio checks passed. Screenshots used for inspection are not included.
