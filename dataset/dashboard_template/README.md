# Dashboard reference simulators

Ten distinct layouts based on the ten PNGs in your uploaded dashboard.zip. Four visual states per layout: 40 states total. This is a Jinja2/Python/Playwright extension for your existing shared screenshot and annotation pipeline.

## Review immediately

Open `previews/index.html` in a browser. It links to all 40 pre-rendered HTML states; no Python setup is required for this gallery. Material Symbols load from Google Fonts and require internet access. Preview actions are visual controls and do not submit data. Use browser Back to return to the gallery.

## Install in your project

Copy the `dashboard_simulators/` directory into `social_media/` beside your `common/` directory. Keep your existing shared modules: `palette_generator.py`, `wcag.py`, `dynamic_system_generator.py`, `viewport.py`, `classes.py`, and `all_common.py`. This ZIP does not replace them. If your root package is named `system`, replace the `social_media` imports in the renderer and test scripts with `system`.

```bash
pip install playwright jinja2 pillow beautifulsoup4
playwright install chromium
python -m social_media.dashboard_simulators.renderers.runner --samples 1 --viewports standard_iphone laptop desktop_fhd
python -m social_media.dashboard_simulators.renderers.runner --page personal_banking --states overview send_money --theme random
python social_media/dashboard_simulators/renderers/runner.py --page workflow_editor --viewports small_mobile ultrawide
python social_media/dashboard_simulators/tests/validate_templates.py
```

Default: all ten pages, all four states, one sample, standard_iphone/laptop/desktop_fhd, four concurrent workers, reference light/dark modes, viewport capture, and saved annotation visualizations. Use `--samples 20`, `--theme random`, `--full-page`, or `--no-visualizations` as needed. All configured common viewport names work through `--viewports`. `--states` is useful with one selected `--page`.

Outputs are written to `dashboard_simulators/output/<page>/`. All states of a page share one folder, with different state-specific filenames. Annotation profiles are `big_components` and `small_elements`. Normal states request scroll positions 0/25/50/75/100; modal and drawer states request only 0. Your shared renderer controls visibility, clipping, duplicate scroll suppression, DPR scaling, YOLO labels, and overlay output.

## Pages and states

| Page key | Reference style | States |
|---|---|---|
| visitor_analytics | MoodyFlow orange analytics | overview, live_traffic, empty, date_picker |
| saas_revenue | Purple SaaS revenue | overview, customers, trial_warning, export_report |
| team_automation | Lime team/workflow workspace | organization, teams, quota_warning, create_scenario |
| basketball | Purple basketball player statistics | player_profile, team_stats, game_live, player_details |
| personal_banking | Soft purple personal finance | overview, transactions, payment_failed, send_money |
| dental_care | Warm dental landing page | landing, services, appointment_success, book_appointment |
| crypto_trading | Dark green crypto workspace | overview, portfolio, market_down, buy_crypto |
| workflow_editor | Node canvas and flow-control sidebar | canvas, running, node_error, configure_node |
| business_finance | Dense business finance overview | overview, invoices, overdue, create_invoice |
| sales_analytics | Orange sales/targets analytics | overview, products, target_reached, filter_dialog |

## Annotations

All Material Symbols glyphs have explicit `icon` annotations, including arrows, row menus, empty/live/warning symbols, workflow nodes, switches, and dialog close/confirm icons. System icons use the annotation classes supplied by your system generator. All buttons, inputs, textareas, native styled checkboxes, tabs, badges, avatars, logos, progress bars, and the scheduling switch carry the supplied labels. Cards, navigation, app bars, sections, illustrations, and dialogs use your component labels. Charts use `section` because the provided big-components profile has no chart class. Plain headings/body text and decorative chart gridlines do not receive invented classes.

Modal/drawer backgrounds and system chrome are marked `data-annotation-skip="true"`. The dialog is outside the skipped shell, so its controls remain eligible. Actual exported classes depend on your shared profile mapping; a label omitted from a profile will not be exported by that profile. Overlap/visibility decisions remain with the shared renderer.

## Scope and validation

Layouts follow the reference colors, hierarchy, chart/table/card arrangements, sidebar types, and content categories. Data is synthetic and seed-stable per sample. These are reference-informed simulations rather than pixel-exact copies. The basketball athlete and dental imagery use simplified code-drawn illustrations; reference photography is not reproduced. The source screenshot borders and surrounding presentation backgrounds are omitted. No screenshot is used as a flattened page background.

Forms do not initiate real transfers, trades, bookings, scenario execution, or invoice delivery. Separate states are selected by the generator/runner or the preview gallery. A pre-rendered preview is one deterministic example; subsequent runner samples vary the synthetic data.

Python compilation passed, and 200 strict Jinja renders (40 states × five system styles) passed checks for valid class names, all glyph/control annotations, checkbox labels, and popup background exclusion. Browser screenshot/layout QA could not be completed because the Chromium download failed in this environment. Run the Playwright renderer in your project to verify final captures, font loading, clipping, and visibility-based labels.
