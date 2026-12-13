# Apple-style screenshot simulator

10 distinct templates, 50 states. Synthetic products, prices and illustrations; not a live storefront. No previews or common_renderer are bundled.

Copy apple_simulator into social_media. Uses your existing social_media.common.all_common.render_page and shared viewport, theme, system, media modules.

```bash
python -m social_media.apple_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.apple_simulator.renderers.runner --page iphone --states configuration tradein_dialog --samples 2
```

Default reference theme follows the Apple-style white/gray/blue palette. --theme dark/light/random uses your accessible theme generator. Each page has a baseline, alternate content/configuration state and three popup states. Cookie consent and third-party advertisements are added synthetic dataset scenarios, not claims about the current Apple site. Three visible browser tabs are simulated chrome; this does not open real external tabs. Controls represent screenshot states, not a checkout backend.

## Annotation contract
btn(..., annotate=true) defaults to enabled. ib explicitly passes annotate=false. Plain text and icon+text buttons label an unpadded inline content span; outlined/filled controls label their whole visible button. Icons remain separate. data-annotate=false is a wrapper flag only; do not suppress its descendants in your extractor. Popup backgrounds have data-annotation-skip=true; dialogs are outside them. Cookie popups use bottom_sheet; other popups use dialog. All icons, images, cards, navigation, tabs, inputs, badges and checkbox controls have explicit labels. Headings and prose are not separate text labels in the two selected annotation profiles.

Checkbox is retained as checkbox, and system chrome is status_bar. If your current profile excludes these classes, extend its mapping or explicitly choose a merge; this package does not alter shared mappings. Check your extractor traverses descendants of unlabelled wrappers and honors ancestor skip flags. Scrolling popup states captures only position 0.

## Assets
Optional photos: ASSETS_ROOT/apple/{mac,iphone,ipad,watch,airpods}/. Without them, original illustrative SVG data URIs are annotated as images. Bundled Material Symbols font is offline. Brand mark is an approximate vector silhouette annotated as icon.

## Validation
python apple_simulator/tests/run_checks.py --templates-only --output apple_simulator/VALIDATION.json
python apple_simulator/tests/run_checks.py --browser-executable /path/to/chromium --output apple_simulator/VALIDATION.json

Browser checks inspect overflow, control content bounds and font glyphs across 16 dimensions in both themes. They do not establish pixel-perfect parity or correctness of your external shared extractor.
Reference: https://www.apple.com/ (navigation/product hierarchy inspected 2026-10-14).

Build validation: 500 strict template/annotation checks passed. Browser installation failed (truncated Chromium download); responsive layouts and shared-extractor bounding boxes are not verified in this build.
