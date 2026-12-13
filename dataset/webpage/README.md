# Ten webpage reference simulators

Built from the ten long webpage screenshots in your uploaded `webpage.zip`. Includes ten styles and five visual states each: 50 states, separate page template entry points, shared layout macros, a data generator, an async Playwright capture driver, and HTML previews.

## Preview

Open `previews/index.html` in a browser, then choose a page state. The 50 previews require no Python setup. Material Symbols require internet access to Google Fonts. The gallery uses browser Back for navigation. Controls are visual examples; they do not send requests, book appointments, process donations, create accounts, or submit forms.

## Integration

Copy `webpage_simulators/` into your existing `social_media/` package. Keep your supplied modules under `social_media/common/`: `all_common`, `classes`, `viewport`, `palette_generator`, `wcag`, `dynamic_system_generator`, and `media_generator`. They are reused, not bundled or overwritten. If your project root is now `system`, change `social_media` imports in the generators, renderers, and tests to `system`.

```bash
pip install playwright jinja2 pillow beautifulsoup4
playwright install chromium
python -m social_media.webpage_simulators.renderers.runner --samples 1 --viewports standard_iphone laptop desktop_fhd
python -m social_media.webpage_simulators.renderers.runner --page legal --states landing consultation_dialog --theme random
python social_media/webpage_simulators/renderers/runner.py --page travel --samples 20 --viewports small_mobile ultrawide
python social_media/webpage_simulators/tests/validate_templates.py
```

Defaults: all pages and all states, one sample, three viewports, four workers, reference light/dark mode, viewport capture, and saved annotation visualizations. Other options: `--theme light|dark|random`, `--full-page`, `--no-visualizations`, and `--states` with a selected `--page`. All names from your common viewport configuration can be passed through `--viewports`.

All states of a page are saved in the same `output/<page>/` folder with state-specific filenames. Both `big_components` and `small_elements` are requested. Normal states request 0/25/50/75/100 scroll captures; dialogs capture only 0. The shared renderer owns bbox extraction, clipping, visibility checks, DPR scaling, YOLO output, and overlay generation. The long-page section structure provides content for scroll captures; use `--full-page` when you also want an entire page capture.

## Page styles and states

| Page | Reference style | States |
|---|---|---|
| legal | ENSAF: dark green, serif legal landing | landing, practice_areas, validation_error, consultation_confirmed, consultation_dialog |
| charity | Donat: green/yellow donation site | landing, campaigns, validation_error, donation_confirmed, donation_dialog |
| real_estate | REALAR: navy luxury property site | landing, properties, validation_error, tour_confirmed, property_dialog |
| fitness | FITKIT: dark red gym website | landing, classes, validation_error, membership_confirmed, membership_dialog |
| pool_services | Poolax: blue pool maintenance site | landing, services, validation_error, quote_confirmed, quote_dialog |
| enterprise_ai | iSON: purple/red enterprise AI | landing, solutions, validation_error, demo_confirmed, demo_dialog |
| travel | Tourm: teal travel/tour website | landing, tour_results, validation_error, booking_confirmed, booking_dialog |
| fintech | Sassa: pastel purple finance product | landing, pricing, validation_error, account_created, signup_dialog |
| solar | SOLAK: navy/green energy website | landing, projects, validation_error, assessment_confirmed, assessment_dialog |
| healthcare | Mediax: blue/green clinic website | landing, doctors, validation_error, appointment_confirmed, appointment_dialog |

Each style has an appropriate hero, metric strip, section order, category cards, feature banner, team or testimonial content, FAQ, article cards, contact form, and footer. Fitness adds a BMI calculator and a class schedule. Travel/property views add filters and metadata. Charity cards add funding progress and the donation form adds amounts/recurrence. Fintech has plan comparison and a signup form. Healthcare has doctor cards and department/date/time fields. Enterprise AI collects company details; solar collects property and energy-bill information.

## Media assets

Optional photos use your supplied `get_random_image()` and are embedded as data URIs. Put images in these folders, based on your common `ASSETS_ROOT`:

```
assets/webpage_templates/<page>/hero/
assets/webpage_templates/<page>/about/
assets/webpage_templates/<page>/feature/
assets/webpage_templates/<page>/team/
```

The current templates use hero/about/feature photos when present; the reserved team slot is available for future portrait integration. Supported formats are those from your shared loader. Without assets, each industry has a separate SVG illustration (scales/books, community, villa, weights, pool, AI network, mountains, phones, solar panels, medical figure). These are annotated as images; they are separate from control icons, which use Material Symbols. No source screenshot is used as a page background. Photo fidelity is not claimed: the reference photography is not bundled or reproduced.

## Annotation coverage

Every control icon is explicitly labeled `icon`: logo marks, navigation arrows, search/menu controls, phone/email/social controls, stars, badges' neighboring symbols, cards' metadata icons, checklist marks, FAQ toggles, errors, confirmations, dialog controls, and footer arrows. System icons retain the classes from your shared system generator.

Buttons and links, native styled checkboxes, inputs/password/date/number fields, textareas, tabs, badges, avatars, logos, and campaign progress bars carry the matching supplied classes. Cards, app bars, navigation groups, forms/sections, illustrations, and dialogs carry component labels. Decorative SVG paths and plain body text are not given invented classes. The native checkbox is labeled `checkbox`; its checkmark is drawn inside that control, rather than mislabeled as a separate icon.

For dialogs, the entire background website and system chrome are marked `data-annotation-skip="true"`. The dialog remains outside that skipped ancestor. All dialog controls remain eligible. Whether a class is exported depends on the mappings in your supplied annotation profiles; classes omitted from a profile are not emitted by that profile.

## Validation and scope

250 strict Jinja template/platform combinations passed (50 states × Android, iOS, Windows, macOS, Ubuntu). Checks cover supported labels, annotations on every icon and native control/link, checkbox labels, dialog inclusion, and background exclusion. Python compilation passed. Previews were generated using your supplied accessible palette and system-bar generator.

Browser visual/layout and bbox QA has not been completed in this environment because Chromium was unavailable after a failed download. Run the included capture driver in your project to validate font loading, responsiveness, overflow, and exported boxes.

These are reference-informed synthetic implementations, not pixel-exact replicas. Content, account/contact data, metrics, article titles, and partner names are synthetic. The reference designs' hierarchy, industry, colors, and key section patterns guide the layouts; smaller screens stack columns and hide desktop navigation. Palette variation can change the reference colors when you choose random/light/dark themes. Preview buttons do not transition between states; choose states in the gallery or generator.
