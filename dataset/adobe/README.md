# Adobe-style screenshot simulator

20 distinct page templates and 120 states: Adobe Home, Products, Creative Cloud, Files, Libraries, Stock, Asset Details, Express, Express Editor, Firefly, Acrobat, PDF Editor, Lightroom, Fonts, Behance, Learn, Tutorial, Pricing, Account and Support. The Adobe ecosystem is broad; this package covers these selected website and web-app surfaces rather than every Adobe desktop application. See STATES.md for every state.

No preview files or common_renderer are included. These are synthetic screenshot scenarios: buttons do not install applications, generate AI images, send signatures, publish projects, charge payments or contact live services.

## Integration
Copy adobe_simulator/ into social_media/. The runner imports your existing social_media.common.all_common.render_page and your shared media, viewport, palette and system modules. If your renderer is in another module, adjust that one import.

```bash
python -m social_media.adobe_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.adobe_simulator.renderers.runner --page express_editor --states design layers export_dialog --samples 2
python -m social_media.adobe_simulator.renderers.runner --page files --theme random --samples 3
```

Reference mode uses a light Adobe-style palette. --theme light/dark/random invokes your shared accessible palette generator. Both big_components and small_elements profiles are requested. All states for one page share one output folder with state-specific filenames. Popup states capture scroll position 0; normal pages capture 0/25/50/75/100. --no-visualizations disables annotation overlays. There is no HTML preview generator.

## Annotation contract
btn(..., annotate=true) defaults to enabled. Plain text buttons and icon+text buttons label an unpadded inner content span. Their hit-area padding and unused width are excluded. Icon+text controls retain a separate icon label. Filled/outlined buttons label the full visible control. Category pills with a visible background or border explicitly use kind=outline.

ib(...) explicitly passes annotate=false; only its child icon receives an annotation. SVG glyphs use cropped viewBoxes and matching aspect-ratio dimensions so narrow glyphs do not acquire square whitespace. Product logo tiles use logo. Browser and in-page tabs use tab; selected underlines use selection_indicator. System chrome uses status_bar/system_icon.

Popup contents are outside data-annotation-skip=true background containers. Cookie preferences use bottom_sheet; dialogs, drawers and popovers use dialog. Visible child controls, images, cards, avatars, badges, switches, sliders and checkboxes have independent labels. Body prose and headings are not separate text labels under the component profiles. Your shared mapping controls exported IDs and is not modified.

Date/file-selection interfaces use text inputs and explicit labeled controls, avoiding unlabelled native picker internals. Range inputs use slider and include the visible track/thumb region. Popup contents below the scroll area are not expected to receive visible annotations until scrolled into view.

## Content and assets
Optional artwork: ASSETS_ROOT/adobe/artwork/ with PNG/JPG/JPEG/WebP files. Without local assets, original offline SVG editorial illustrations are used. These are not official Adobe assets. People, projects, filenames, tutorial content, account values, offers, prices, licensing terms and credit balances are fictional examples. Fonts are browser fallbacks in a type-browsing simulation, not activated font files. The Firefly-style results are offline illustrations, not AI service output.

Marketing pages, creative dashboards, asset grids, tables, typography samples, color libraries and editors have distinct layouts. Multiple labeled sample advertisements are included for dataset diversity; they are additions, not claims about Adobe's advertising layout. Editors keep their canvas/tool/property structure and omit the extra ad rail. Three browser tabs are drawn as synthetic chrome; no actual external tabs are opened.

## Validation
```bash
python adobe_simulator/tests/run_checks.py --templates-only --output adobe_simulator/VALIDATION.json
python adobe_simulator/tests/run_checks.py --browser-executable /path/to/chromium --output adobe_simulator/VALIDATION.json
python social_media/adobe_simulator/tests/shared_annotations.py --all-popups --browser-executable /path/to/chromium --output shared_annotations.json
```

Template checks cover class labels, button bounds markup, form controls and popup isolation. Browser checks cover every state in two themes across 16 viewport dimensions. The shared-extractor script checks raw annotations AND the small_elements profile, verifies popup background exclusion, and looks for missing fully visible popup children. It tests the supplied extractor snapshot; later edits to your common code may behave differently. This is a responsive approximation, not pixel-perfect parity. See VALIDATION.json and SHARED_VALIDATION.json for actual results. Inspection screenshots are not deliverables and are not bundled.

Official references consulted 2026-10-20:
https://helpx.adobe.com/creative-cloud/apps.html
https://helpx.adobe.com/creative-cloud/apps/work-with-cloud-documents/manage-cloud-storage/cloud-document-faqs.html
https://helpx.adobe.com/ca/firefly/web/access-your-files/files-overview.html
https://experienceleague.adobe.com/en/docs/creative-cloud-enterprise-learn/cce-learning-hub/expressoverview/overview-express

Build results: 1,200 template checks and a final coverage matrix of 3,840 layouts across 16 viewport sizes in two themes passed. The initial account-row overflow was corrected and all 192 account layouts were rechecked. Follow-up checks covered 80 layouts using the supplied system generator and 32 updated Creative Cloud label layouts. All 91 shared-extractor cases passed, checking 801 fully visible popup child elements, including the small_elements profile. Python 3.11 syntax and icon aspect ratios passed.
