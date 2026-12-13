# Browserbase + DoorDash Merchant reference simulators

Built from the 13 uploaded screenshots: seven Browserbase references and six DoorDash Merchant references. This package includes 12 page types and 48 states. Browserbase Web 65 and 81 are represented by the same agent-run page with its optimization drawer state.

Copy `reference_simulators/` into your existing `social_media/` package. The shared classes, viewport, palette_generator, wcag, dynamic_system_generator, and all_common modules supplied in the conversation must exist under `social_media/common/`. If your shared renderer has another filename, adjust `renderers/common_renderer.py`.

```bash
pip install playwright jinja2 pillow
playwright install chromium
python -m social_media.reference_simulators.renderers.runner --app all --samples 1 --viewports laptop desktop_fhd
python -m social_media.reference_simulators.renderers.runner --app browserbase --page agent_run --viewports standard_iphone laptop
python -m social_media.reference_simulators.renderers.runner --app doordash --page orders --theme dark
```

Direct script execution also works from an installed project:

```bash
python social_media/reference_simulators/renderers/runner.py --app browserbase
```

Defaults: all apps/pages/states, one sample, three viewports (standard_iphone, laptop, desktop_fhd), light theme, four workers. Use `--theme random`, `--full-page`, or `--no-visualizations`. Every sample renders EVERY state. Each page has one shared output folder, with state-specific filenames. Both requested profiles and visualizations are enabled. Modal and drawer states capture scroll 0; normal states request 0/25/50/75/100 (the shared renderer skips near-duplicate positions).

| App / Page | Screenshot reference | States |
|---|---|---|
| Browserbase overview | Web 16 | populated, empty, date_picker, project_picker |
| Browserbase sessions | Web 20 | populated, filtered, empty, filter_dialog |
| Browserbase session replay | Web 21 | replay, paused, network, session_expired |
| Browserbase agents | Web 45 | populated, empty, running, create_agent |
| Browserbase agent run | Web 65, Web 81 | complete, running, failed, optimization |
| Browserbase functions | Web 87 | invocations, failed, empty, deploy_function |
| DoorDash dashboard | Web 27 | overview, announcements, empty, date_picker |
| DoorDash onboarding | Web 28 | checklist, menu_review, logo_upload, ready |
| DoorDash sales | Web 50 | overview, orders, empty, create_report |
| DoorDash product mix | Web 75 | populated, searched, empty, channel_picker |
| DoorDash cancellations | Web 94 | overview, categories, empty, date_picker |
| DoorDash orders | Web 133 | active, scheduled, history, order_details |

Layout follows the references: persistent workspace sidebar, slim header, metric cards, analytics tables, replay viewport and event logs, trace/results split, optimization drawer, merchant insight cards, menu checklist, sales chart, product table, cancellation metrics, order-detail drawer. Smaller widths hide the desktop sidebar and show a menu button. Charts are exact inline SVG drawn from illustrative synthetic values, with a section annotation because the supplied big-component profile has no chart class. Table rows are not mislabeled as cards.

Icons are Material Symbols from Google Fonts; network access is needed to display them. Every glyph has an explicit icon annotation. Native dropdowns are represented by annotated buttons with explicit arrows. Checkboxes have appearance:none and their tick belongs to the annotated checkbox control. Popups skip all background application and system chrome annotations. Dialog descendants remain annotated.

No source screenshots are used as page backgrounds; all controls are independent HTML elements. No Mobbin footer, screenshot email address, or real account data is reproduced. Logos are typographic approximations. Food photographs are not included; the supplied media loader can be integrated if you provide merchant assets. The session replay is an illustrative still UI, not a real video. Buttons display synthetic screenshot states and do not connect to Browserbase, DoorDash, accounts, uploads, deployment, or order fulfillment.

These are reference-informed simulations, not pixel-identical production replicas. Some added states extend beyond the provided screenshots. System chrome and light/dark theme variation are dataset additions. Shared common modules are not bundled or overwritten.
