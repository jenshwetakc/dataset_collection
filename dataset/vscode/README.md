# Visual Studio Code synthetic UI simulator

Ten distinct workbench views with four visual states each. Includes generators, Jinja templates/macros, an async Playwright driver for your shared pipeline, 80 dark/light HTML previews, a bundled Material Symbols font, and repeatable annotation/layout checks.

## Preview and install

Open `previews/index.html` to choose a view and state. Font files are bundled; no CDN connection is required. These are visual states for screenshots, not a functioning IDE: buttons do not execute code, install extensions, run git, or access your files.

Copy `vscode_simulator/` into your existing `social_media/` package, alongside `common/`. Your supplied `all_common`, `classes`, `viewport`, `palette_generator`, `wcag`, and `dynamic_system_generator` modules are reused. If the root package is `system`, change `social_media` imports in `renderers/` to `system`.

```bash
pip install playwright jinja2 pillow beautifulsoup4
playwright install chromium
python -m social_media.vscode_simulator.renderers.runner --samples 1
python -m social_media.vscode_simulator.renderers.runner --page editor --states editing split --viewports small_mobile laptop ultrawide
python social_media/vscode_simulator/renderers/runner.py --page settings --theme random --samples 20
python social_media/vscode_simulator/tests/validate_annotations.py
python social_media/vscode_simulator/tests/validate_layout.py
```

The default driver renders every state at all 16 supplied viewports, with four workers, saved visualizations, and both `big_components` / `small_elements` profiles. `--theme reference` uses familiar VS Code dark workbench colors; `--theme light|dark|random` uses your accessible palette generator. The gallery contains both reference dark and reference light modes. `--full-page` and `--no-visualizations` are optional. Default sample count is one; increase with `--samples`.

All states of a view share `output/<page>/` with unique state-specific filenames. The workbench fills the viewport and its panes scroll independently, so the driver captures document scroll 0. Full-page capture does not expand independently scrolling editor/sidebar panes. Further pane-scroll captures can be added to the shared renderer if needed. The shared renderer retains responsibility for clipping, visibility checks, DPR scaling, exported profile labels, and overlay output.

## Views and states

| View | States |
|---|---|
| Welcome | recent, empty, walkthrough, workspace_trust |
| Editor | editing, split, unsaved, find_widget |
| Search | results, replace, no_results, replace_confirm |
| Source Control | changes, staged, clean, commit_dialog |
| Run and Debug | launch, paused, running, breakpoint_dialog |
| Extensions | marketplace, installed, installing, extension_details |
| Terminal / Problems | shell, build, problems, task_picker |
| Settings | user, workspace, modified, reset_dialog |
| Notebook | ready, executed, cell_error, kernel_picker |
| Diff / Merge | modified, inline, merge_conflict, resolve_dialog |

The activity bar, primary sidebar, editor tabs, breadcrumbs, code gutter/minimap, integrated bottom panel, status bar, and modal quick picks follow VS Code's workbench organization. The desktop layouts are informed by [VS Code's official user-interface documentation](https://code.visualstudio.com/docs/editing/getting-started/userinterface) and [custom-layout documentation](https://code.visualstudio.com/docs/configure/custom-layout).

These are synthetic approximations, not pixel-exact native screenshots. Material Symbols replace Codicons, the small title logo is a typographic approximation, code/data are illustrative, and mobile layouts are adaptations for dataset generation. Native VS Code should not be inferred to use these compact layouts.

## Exact button annotation rules

The macro signature has `annotate=true` by default:

```jinja2
{{ btn('Open Folder…', 'folder_open', 'open_folder') }}
{{ btn('Commit', 'check', 'commit', kind='filled') }}
{{ btn('Cancel', '', 'cancel', kind='outline') }}
{{ btn('', 'close', 'close_dialog', annotate=false) }}
```

`ib(glyph, key)` is a convenience wrapper that explicitly calls `btn(..., annotate=false)`.

| Appearance | Annotated target |
|---|---|
| Plain text | Inner text span, without hit-target padding/unused width |
| Plain icon + text | Inner icon-and-text span, including their gap; icon remains separately labeled |
| Filled / outlined | Entire visible button, including padding and outline; icon remains separately labeled |
| Icon only | No button annotation on wrapper or content; icon remains labeled |

Plain buttons annotate `.button-content`, an inline-flex span with zero padding and intrinsic content width. The outer wrapper retains the larger click target without receiving a button class. Filled/outlined buttons label the outer wrapper. `data-annotate="false"` is descriptive; the shared extractor's effective exclusion is achieved by omitting `data-class` from icon-only wrappers. No `data-annotation-skip` is placed on these wrappers, because that would incorrectly exclude their icon descendants.

Every rendered Material symbol has an icon class, including status/system icons, row menus, breakpoint symbols, dialog controls, and sidebar arrows. Native checkboxes are labeled checkbox, with the checkmark inside the checkbox control. Tabs remain tabs rather than mislabeled buttons. Plain text and decorative minimap/chart lines do not receive invented labels. Profile membership remains governed by your shared classes module.

Modal states skip all background workbench/system annotations. Dialog controls remain outside the skipped shell. The editor's Find widget is nonmodal: the background editor remains eligible.

## Responsive behavior

All 16 common viewport sizes are supported. Below 600 px, editor-focused views hide the sidebar; sidebar-focused Search, Source Control, Debug, and Extensions views show that sidebar and hide the editor. The extension-details state remains editor-focused. Below 800 px, split editors stack vertically. Optional title/status controls collapse at narrower widths. Landscape layouts reduce panel height, and all pane content scrolls inside its allocated area. No fixed minimum desktop width is forced onto compact screens.

## Validation

- 400 strict template/state/theme/platform renders passed.
- 80 preview structural checks passed for all four button rules, preserved icon labels, checkbox labels, and modal exclusion.
- 1,280 Chromium layout checks passed: 40 states × two themes × all 16 viewports. Checks cover workbench/document overflow, container bounds, button-content overflow, duplicate icon-only wrapper labels, font loading, and unsupported icon ligatures.
- 90 additional system-style layout checks passed across five system styles, both themes, and representative compact/landscape/desktop sizes.
- Representative desktop, compact, landscape, search, notebook, and dialog screenshots were visually inspected.
- Your supplied annotation extractor was exercised on desktop editor, compact search, and compact settings-dialog previews: 123, 46, and 9 visible annotations respectively. Only dialog/control annotations were returned for the modal preview.

These checks establish structural/layout behavior for the shipped reference themes, not an exhaustive pixel-fidelity or every-annotation accuracy guarantee. Random accessible themes and changes to your common renderer should be tested in your project. `tests/validate_layout.py` can use `--executable /path/to/chromium` for a custom browser and writes a JSON results file. Browser-test screenshots are not bundled.

Material Symbols license is included at `assets/FONT_LICENSE.txt`.
