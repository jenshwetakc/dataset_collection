# Stack Overflow synthetic UI simulator

Ten page templates and four states per page: 40 states. No preview HTML or preview gallery is included. The ZIP contains the templates, generator, async Playwright runner, shared-renderer import wrapper, bundled Material Symbols font, and validation script.

## Integrate with your project

Copy `stackoverflow_simulator/` into your existing `social_media/` package beside `common/`. Reuse your supplied `all_common`, `classes`, `viewport`, `palette_generator`, `wcag`, and `dynamic_system_generator` modules. They are not bundled or overwritten. If your root package is named `system`, replace `social_media` imports in `renderers/` with `system`; the optional common-generator import in the test script can also be updated.

```bash
pip install playwright jinja2 pillow beautifulsoup4
playwright install chromium
python -m social_media.stackoverflow_simulator.renderers.runner --samples 1
python -m social_media.stackoverflow_simulator.renderers.runner --page question --states answered closed flag_dialog --viewports small_mobile laptop ultrawide
python social_media/stackoverflow_simulator/renderers/runner.py --page tags --samples 20 --theme random
python social_media/stackoverflow_simulator/tests/run_checks.py
```

The driver defaults to all ten pages, every state, all 16 common viewports, four workers, reference light theme, viewport captures, and saved visualizations. Use `--theme light|dark|random` to use your shared accessible palette generator; `--theme reference` uses the familiar light Stack Overflow color scheme. Both reference light/dark themes are available through `reference_theme()` and are exercised by the tests. `--full-page` and `--no-visualizations` are supported.

All states of a page are saved together in `output/<page>/` with state-specific filenames. Annotation profiles are `big_components` and `small_elements`. Normal pages request 0/25/50/75/100 scroll captures; modal states capture 0 only. Clipping, occlusion, DPR conversion, label mappings, YOLO output, and annotated overlays are handled by your shared renderer.

## Page templates and states

| Template | States |
|---|---|
| questions.html | newest, active, unanswered, filter_dialog |
| question.html | answered, bounty, closed, flag_dialog |
| ask.html | writing, validation, preview, discard_dialog |
| search.html | results, advanced, empty, filter_dialog |
| tags.html | popular, name_order, watched, tag_dialog |
| users.html | reputation, new_users, moderators, empty |
| profile.html | summary, activity, badges, edit_dialog |
| saves.html | lists, empty, collection, rename_dialog |
| collectives.html | explore, joined, overview, join_dialog |
| settings.html | profile, preferences, notifications, delete_dialog |

The `ask` page's `preview` state means a question-review section rendered by that page template; it is not a separate preview artifact or gallery. Each page has its own Jinja entry point extending the shared shell, with its own content structure. Questions are list sections with compact statistics rather than arbitrary dashboard cards. Question details include votes, code, authors, tags, comments, an answer, and an answer editor; closed questions omit the new-answer editor. Forms, tag/user directories, profiles, saved lists, and collective cards use their appropriate layouts.

## Annotation rules

The button macro has `annotate=true` by default. `ib(glyph,key)` explicitly passes `annotate=false` for an icon-only wrapper.

```jinja2
{{ btn('Share', '', 'share') }}
{{ btn('Watch', 'visibility', 'watch') }}
{{ btn('Ask Question', '', 'ask', kind='filled') }}
{{ btn('Filter', 'filter_list', 'filter', kind='outline') }}
{{ btn('', 'close', 'close_dialog', annotate=false) }}
```

| Control | Bounding target |
|---|---|
| Plain text | Inner text content; padding and unused wrapper width excluded |
| Plain icon + text | Combined icon-and-text content span, including the gap; icon remains independently labeled |
| Filled / outlined | Entire visible button, including padding and border; any icon remains independently labeled |
| Icon only | Icon span only; no button annotation on the wrapper or inner content |

Plain buttons annotate a zero-padding inline-flex content span. Filled/outlined buttons annotate the outer button. Icon-only wrappers omit `data-class`; their icons retain `data-class="icon"`. The wrapper's `data-annotate="false"` is descriptive: omission of `data-class` makes this work with your existing extractor. No annotation-skip attribute is put on an icon-only wrapper, because that would incorrectly remove the icon annotation too.

All Material control icons are explicitly labeled, including menus, search, votes, bookmarks, authoring tools, flags, profile indicators, and modal controls. Native checkboxes are labeled `checkbox` and contain their own visual checkmark. Tags are filled button controls with visible bounds; sorting/navigation tabs are labeled `tab`. Avatars, badges, logos, navigation, sections, cards, app bars, and dialogs use supplied classes. Plain prose, timestamps, code characters, and decorative logo paths do not receive invented labels. The branding SVG is a logo approximation; UI control icons use Material Symbols.

Modal states mark all background content and system chrome `data-annotation-skip="true"`. Dialogs are outside the skipped shell, so their inputs, checkboxes, buttons, and icons remain eligible. Which global classes are exported depends on your common profile mappings.

## Layout and validation

At smaller widths, the right sidebar disappears first, then the left navigation. Search moves to its own header row. Compact headers use the logo mark to preserve room for authentication controls. Question statistics become a horizontal row; tag/user grids and settings/profile/list layouts stack as needed. Code blocks scroll internally, while the page scrolls vertically.

Validation results are included in `VALIDATION.json`:

- 400 strict template/state/theme/platform renders passed using the supplied system generator.
- 1,280 Chromium layout checks passed: 40 states × both reference themes × all 16 viewports.
- Checks covered horizontal overflow, content/sidebar/dialog bounds, font loading, unsupported icon ligatures, content padding, icon-only wrapper duplication, all native control labels, and dialog background exclusion.
- Representative desktop question-list, compact question-detail/dialog, landscape form, and tablet tag-directory captures were visually inspected. These internal captures are not bundled.
- The supplied shared extractor returned 97 annotations for the desktop question list, 23 for compact question details, and 6 for the compact account-deletion dialog. Explicit checks confirmed that plain content widths and filled/outlined button widths match their intended DOM targets, icon-only wrappers are absent, and modal backgrounds are excluded.

Run only structural checks with `tests/run_checks.py --templates-only`. For a custom Chromium installation, pass `--browser-executable /path/to/chromium`. The tests render in memory and write only a JSON report. They use your common system generator when available and a small standalone system fixture otherwise.

These are reference-informed synthetic UI states rather than a live Stack Overflow client or pixel-exact copy. Questions, users, counts, articles, and collective names are illustrative; controls do not post questions, vote, join communities, or modify accounts. Some modal controls simplify the production UI. Random palette themes and changes to the shared renderer should be validated in your project.

Design references: [Questions](https://stackoverflow.com/questions), [search help](https://stackoverflow.com/help/searching), [tag help](https://stackoverflow.com/help/tagging), and [Collectives help](https://stackoverflow.com/help/collectives-what-are). Material Symbols are bundled for offline rendering; their license is included in `assets/FONT_LICENSE.txt`.
