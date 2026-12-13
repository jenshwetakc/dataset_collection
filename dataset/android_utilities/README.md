# Android Clock, Calendar and Calculator

22 page entry templates, 132 named states. A researched synthetic dataset pack with reusable Jinja layouts and seeded Faker data, an Android status bar, a bundled Material Symbols font, semantic IDs, state-specific dialogs and scroll indicators. No preview or common renderer is included.

## Integration

Place this folder under `social_media/android_utilities`. Install requirements.txt and your usual Playwright Chromium runtime. Run from your project parent:

```bash
python -m social_media.android_utilities --samples 1 --viewports standard_android
python -m social_media.android_utilities --apps calendar --pages calendar_week calendar_month --viewports small_mobile tablet_portrait ultrawide
python -m social_media.android_utilities --pages calculator_scientific --states degrees radians inverse --samples 2 --viewports standard_android
```

The runner renders EVERY selected state for every sample, not one random state. `config.py` controls samples, pages, states, workers, themes, viewport names, scroll percentages, annotations and advertising. Defaults: four workers, five viewports, 0/25/50/75/100% document scroll. Fixed calculator/ringing screens and modal states capture at 0%. Sheet content has an independent native scrollbar. To capture deep sheet states, have your renderer scroll `.sheet-body`; this adapter does not claim to do that automatically.

`COMMON_RENDERER_MODULE` defaults to `social_media.common.all_common`. Change that to your actual common renderer module. It calls the supplied `render_page` interface using context_key `app_data`. Your shared palette, viewport, dynamic system and renderer modules are dependencies, not duplicated here. Their actual files were not attached in this turn; integration with their precise implementation remains to be checked. Unknown page/state arguments fail early. CLI `--assets-dir` is inherited but unused because these utilities do not use photographic content.

## Pages and diversity

Clock: alarms, alarm editor, ringing, world clock, timer, stopwatch, bedtime, settings. Calendar: schedule, day, week, month, event details, event editor, tasks, search, settings. Calculator: basic, scientific, history, unit converter, settings. Complete states are in page_states.json. Dense content belongs in scrollable lists (20 alarms, 12 world clocks, 90 events, 50 tasks, 100 history entries); native keypad and ringing views deliberately remain sparse. Calendar hour grids scroll vertically with horizontal overflow on narrow phones. Wider layouts are synthetic adaptations of Android patterns.

Faker produces names, event titles, descriptions, companies, task labels and guest emails. Time zones use zoneinfo at a fixed December 6, 2026 Seoul reference instant. Month grids use Python calendar, including January 2027. Calculation history operands/results and conversion values are consistent fixed arithmetic, not random prose. Main calculator controls depict states and do not evaluate arbitrary user input. There is no backend, live notification scheduling, real permissions, account access, purchasing or live currency data.

## Ads

`INCLUDE_SYNTHETIC_ADS=True` adds multiple plainly labeled fictional advertisements to agenda, world-clock, task and history lists. These are dataset augmentation variants. They are not asserted to occur in Google's stock Clock, Calendar or Calculator. Set False for reference-style ad-free captures. No ads cover keypad, timing controls or modal dialogs.

## Annotations

Text-only buttons annotate a tight inline `.content` span. Icon+text buttons annotate the combined span and retain the icon. Filled/outlined buttons annotate the whole visible shape and expose `data-button-bounds="visible"`. Icon-only wrappers have literal `annotate="false"` and `data-annotate="false"`, no button class, and an icon annotation. Standard icons have fixed 22×22 boxes (16×16 status icons); wrapper touch target padding is excluded.

Semantic seeds are readable `data-semantic` attributes. Runtime scene.js prefixes each with page/state plus a unique occurrence number. `window.androidUtilitiesDebug()` returns class, bounds and ancestor suppression state for debugging. Your renderer must honor `data-annotation-skip` on ancestors: when a modal is shown the application is suppressed, leaving only the active dialog and its children. Overlay/dialog use data-occluder=false. Bottom navigation and gesture surfaces are occluders. Heads-up notifications occupy document flow so they do not cover another labeled element. Component and small-element profiles intentionally describe different hierarchy levels; do not flatten them if you want exclusive boxes.

Radio choices use native radios but map to `checkbox` to match the supplied class vocabulary. Other classes include input_field, search_bar, icon, button, avatar, card, section, status_bar, navigation_bar, app_bar, tab, chip, slider, switch, selection_indicator and progress_bar. Map classes to your local registry where required. Static text does not get button labels. Scrollbar thumb reflects actual document position and is hidden if nothing scrolls.

## Checks

Install requirements-dev.txt and run `python tests/validate.py` inside this folder. All states are rendered with StrictUndefined; tests check Faker reproducibility, button policy, modal suppression and Python compilation. VALIDATION.json records the actual result. Browser geometry/visibility and generated-theme contrast have not been validated in this host; run your normal Playwright renderer before dataset production. Font license is in assets/FONT_LICENSE.txt.
