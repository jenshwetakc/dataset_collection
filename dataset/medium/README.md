# Medium-style screenshot simulator

16 distinct page templates and 96 states. Densely populated home/following feeds, explore, search, topics, reading, profiles, publications, library, list detail, editor, story management, stats, notifications, membership and settings. Fictional authors, stories, metrics, plan prices and sponsors. No preview files or common_renderer included.

## Install and run
Copy medium_simulator/ into social_media/. The runner imports your existing social_media.common.all_common.render_page; change that import if your renderer is in another module.

```bash
python -m social_media.medium_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.medium_simulator.renderers.runner --page story --states full_story responses_drawer --samples 2
```

All states share one folder per page; filenames carry the state. Both big_components and small_elements profiles are requested. Popup states capture position 0; regular pages capture 0/25/50/75/100. --theme reference uses the Medium-style white/black/green palette; --theme random invokes your accessible palette generator. --no-visualizations disables your extractor's annotation overlays. No HTML previews are generated.

## Annotation behavior
btn(..., annotate=true) defaults to enabled. Plain buttons annotate an unpadded inner content span, excluding hit-area padding. Filled/outlined buttons annotate the whole visible control. ib(...) explicitly passes annotate=false, leaving only its separate icon annotation. SVG glyphs have cropped viewBoxes and matching aspect-ratio dimensions, so narrow glyphs do not acquire a square box. System icons use the bundled Material Symbols font.

Popups live outside data-annotation-skip=true background containers. Cookie panels use bottom_sheet; drawers, popovers and other overlays use dialog. Their controls, cards, images, avatars, switch controls and checkboxes have separate class labels. Browser tabs and in-page tabs use tab; selected underlines use selection_indicator. Logo uses logo; system chrome uses status_bar/system_icon. Your shared class mapping owns exported IDs. This package does not change it.

Body headings and prose are not separately labeled text under the two component profiles. Date/time fields and image selection are simulated with text inputs and explicit labeled calendar/image buttons, avoiding unlabelled browser-native picker controls. Icons are explicit SVG labels.

## Realism and scope
The content structure follows Medium's documented homepage, lists, publications and author tools. Multiple labeled sample ads appear in rails, between story groups and in selected article sections. They are requested synthetic additions, not a claim that Medium has this advertising layout. Membership pricing is illustrative. Three browser tabs are simulated inside page chrome; no external tabs are opened. Controls produce screenshot states; they do not publish, bill, send messages, or upload to a service.

Optional story photos: ASSETS_ROOT/medium/stories/{jpg,jpeg,png,webp}. Without assets, original SVG editorial illustrations are used and labeled image. Fictional initials supply avatar content. Sample seed changes article ordering and imagery.

## Checks
```bash
python medium_simulator/tests/run_checks.py --templates-only --output medium_simulator/VALIDATION.json
python medium_simulator/tests/run_checks.py --output medium_simulator/VALIDATION.json
```
The browser mode checks all 96 states in two themes across 16 viewport dimensions without saving previews. See VALIDATION.json for the checks actually executed; template success does not establish viewport alignment or shared-extractor correctness.

Official references consulted 2026-10-15:
https://help.medium.com/hc/en-us/articles/115012586467-Your-homepage
https://help.medium.com/hc/en-us/articles/214993247-Create-and-manage-lists
https://help.medium.com/hc/en-us/articles/34508714374679-Info-Homepage-Customizing-your-publication-settings-and-layout
https://medium.com/blog/what-you-can-do-with-medium-3d1e847e366c

Optional integration check after installation: `python social_media/medium_simulator/tests/shared_annotations.py`. This checks button bounds, icon-only exclusions and dialog isolation against your installed extractor.

Build validation: 960 template/annotation checks passed (96 states × two themes × five fallback platform bars), followed by checks of all 96 final revised states, icon aspect ratios and Python 3.11 syntax. Browser and shared-extractor checks were not executed because Chromium is unavailable.
