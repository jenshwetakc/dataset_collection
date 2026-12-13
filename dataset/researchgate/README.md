# ResearchGate-style research network simulator

10 separate page templates, 60 screenshot states: feed, search, publication, profile, questions, question detail, network, jobs, messages, settings. Fictional people, publications, metrics, institutions and advertisements. No previews or common_renderer included. Visual scenarios do not send messages, upload files, apply to jobs or contact live services.

## Integration
Copy researchgate_simulator/ into social_media/. The runner imports your existing social_media.common.all_common.render_page. Change only that import if your shared renderer lives in another module.

```bash
python -m social_media.researchgate_simulator.renderers.runner --page all --samples 1 --viewports small_mobile standard_iphone tablet_portrait laptop desktop_fhd
python -m social_media.researchgate_simulator.renderers.runner --page publication --states request_only citation_dialog --samples 2
```

All states use one output folder per page; filenames contain the state. Both annotation profiles are requested. Popup captures use scroll position 0; regular pages use 0/25/50/75/100. --theme reference uses the ResearchGate-style teal/white palette; --theme random uses your theme generator. Set --no-visualizations to disable annotation overlays. No HTML preview generation exists.

## Annotation rules
- btn(..., annotate=true) defaults to enabled. Plain controls annotate an unpadded inner span with tightly fitting icon+label content. Their hit-area padding is excluded.
- Filled and outlined controls annotate the entire visible button.
- ib(...) explicitly passes annotate=false; no button class is emitted, but its SVG icon is annotated independently.
- SVG icons use cropped viewBoxes and no CSS padding or reserved square width. Large hit targets do not enlarge the icon annotation.
- Popup content is outside the data-annotation-skip=true background. Cookie panels are bottom_sheet; other popups are dialog. Child inputs, images, cards, switches, checkbox controls, icons and buttons retain their own labels.
- Body text and headings are not separate text labels in these two component profiles.
- Logo uses logo; system chrome uses status_bar/system_icon; checkboxes use checkbox. Your shared mapping determines exported IDs. The package does not rewrite class mappings.

Three browser tabs are drawn inside the synthetic chrome; no real external tabs are opened. Popovers are exclusive overlay states following your popup-background exclusion rule. The sample ad and cookie preferences are included for dataset diversity, not exact live-site reproductions.

Optional figure assets: ASSETS_ROOT/researchgate/figures/{png,jpg,jpeg,webp}. Otherwise original local SVG experiment illustrations are used. Avatars are fictional initials. Content and researcher ordering vary deterministically with the sample seed. Icons are inline SVG; the bundled Material Symbols font is used only by the shared-style system bar.

## Validation
```bash
python researchgate_simulator/tests/run_checks.py --templates-only --output researchgate_simulator/VALIDATION.json
python researchgate_simulator/tests/run_checks.py --output researchgate_simulator/VALIDATION.json
```
The browser mode tests 16 viewport dimensions in light/dark themes without writing previews. This is a responsive approximation, not a pixel-perfect clone. See VALIDATION.json for checks actually executed.

Official reference sources consulted 2026-10-15:
https://www.researchgate.net/search
https://help.researchgate.net/profile/what-is-my-profile
https://help.researchgate.net/research-and-publications/discovering-and-requesting-research
https://help.researchgate.net/getting-started

Optional shared-extractor check after installation: `python social_media/researchgate_simulator/tests/shared_annotations.py`. This checks exported boxes and popup isolation against your actual extractor.

Build status: 600 strict template/annotation checks passed (60 states × two themes × five fallback platform bars). Python 3.11 syntax passed. Browser download failed with a truncated archive, so responsive layout and shared-extractor box checks were not executed in this environment.
