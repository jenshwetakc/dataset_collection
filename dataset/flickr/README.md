# Flickr-style screenshot simulator

20 distinct page templates and 120 states: Home, Explore, Search, Photo Details, Photostream, Albums, Album Details, Favorites, Galleries, Gallery Details, Groups, Group Details, Discussions, Contacts, Camera Roll, Upload, Organizer, Statistics, Pro and Settings. See STATES.md for all states.

No previews or common_renderer are included. These are synthetic screenshot scenarios: controls do not upload, delete, send messages, subscribe, charge payments, or contact live Flickr services.

## Integration
Copy flickr_simulator/ into social_media/. The runner imports your existing social_media.common.all_common.render_page and your shared media, viewport, palette and system modules. Adjust that import if your common renderer is in another module.

```bash
python -m social_media.flickr_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.flickr_simulator.renderers.runner --page photo_detail --states overview exif share_dialog --samples 2
python -m social_media.flickr_simulator.renderers.runner --page albums --theme random --samples 3
```

Reference mode uses a light Flickr-style palette with a dark navigation bar. --theme light/dark/random invokes your shared accessible palette generator. Both big_components and small_elements profiles are requested. States share one output folder per page with state-specific filenames. Popup states capture position 0; ordinary pages capture 0/25/50/75/100. --no-visualizations disables annotation overlays. No HTML preview generation exists.

## Annotation behavior
btn(..., annotate=true) defaults to enabled. Plain text and icon+text controls label an unpadded inner content span, excluding hit-area padding. Icon+text controls retain their separate icon label. Filled/outlined controls label their whole visible button. Filled category pills explicitly use kind=outline.

ib(...) explicitly passes annotate=false; its wrapper has no button class, while the SVG glyph remains labeled icon. SVG glyphs have cropped viewBoxes and matching aspect ratios. Social icon wrappers also explicitly disable button annotations. Badges use width:fit-content plus non-stretch alignment to avoid excess annotation width.

Popup content sits outside data-annotation-skip=true backgrounds, including the skipped system bar and footer. Cookies use bottom_sheet; other dialogs, drawers and popovers use dialog. Their visible child icons, buttons, inputs, avatars, images, cards, switches, sliders and checkboxes retain independent labels. Browser and in-page tabs use tab; selected underlines use selection_indicator. Your existing class mapping owns exported IDs and is not modified. Body prose and headings are not separately labeled text in the two component profiles.

Date and file-selection interfaces use simulated text inputs and explicit annotated controls, avoiding unlabelled native picker internals. Offscreen popup children are not expected to receive visible annotations until scrolled into view.

## Footer and advertisements
The footer includes a Flickr-style wordmark, Apple App Store and Google Play store badges, Instagram/Facebook/YouTube symbols, navigation links, and a newsletter form. Wordmarks and store glyphs use logo. Store badges are filled buttons with a separate logo annotation. Social symbols are icon-only controls with annotate=false wrappers. These are approximate vector brand representations for screenshot simulation; the footer is not a pixel-perfect copy of the live site.

Multiple labeled sample advertisements use three different fictional sponsor concepts. They appear in content and rails for dataset diversity and do not connect to advertising services. Browser tabs are simulated chrome; no actual external tabs are opened.

## Photos and content
Optional photo assets: ASSETS_ROOT/flickr/photos/ with PNG/JPG/JPEG/WebP files. Without these, original offline SVG scene illustrations are used. The package contains illustrative placeholders, not real photographs or official Flickr image assets. People, photos, groups, albums, comments, EXIF, statistics, privacy choices, prices and membership terms are fictional. The album map is an illustrative interface with no actual geographic coordinates.

Grid, justified-style, list, slideshow and management views use separate DOM elements rather than flattened screenshots. Photostream and group covers wrap their identity/action blocks at narrow widths.

## Validation
```bash
python flickr_simulator/tests/run_checks.py --templates-only --output flickr_simulator/VALIDATION.json
python flickr_simulator/tests/run_checks.py --browser-executable /path/to/chromium --output flickr_simulator/VALIDATION.json
python social_media/flickr_simulator/tests/shared_annotations.py --all-popups --browser-executable /path/to/chromium --output shared_annotations.json
```

Browser checks cover all 120 states in two themes across 16 viewport dimensions. They inspect document/card overflow, button content bounds, icon aspect ratios and cover containment. Shared-extractor checks use the supplied extractor source snapshot, validate raw annotations and the small_elements profile, and check fully visible popup children and footer logo controls. Later edits to your common code may behave differently. Exact executed results are in VALIDATION.json and SHARED_VALIDATION.json. Inspection screenshots are not bundled.

Official references consulted 2026-10-21:
https://www.flickr.com/
https://www.flickrhelp.com/hc/en-us/articles/4404064213524-Keep-your-Flickr-content-organized
https://www.flickrhelp.com/hc/en-us/articles/4404064313620-View-and-manage-your-items-within-the-Camera-Roll
https://www.flickrhelp.com/hc/en-us/articles/4404078011156-Get-started-with-Flickr-groups

Build results: 1,200 template checks and 3,840 layout checks passed. Visual inspection led to improved narrow-screen cover wrapping; all 384 affected layouts were rechecked. Follow-up checks covered 96 advertisement layouts and 120 layouts using the supplied platform-bar generator. All 79 shared-extractor cases and four footer extraction cases passed. Python 3.11 syntax, final template rendering and icon aspect ratios passed.
