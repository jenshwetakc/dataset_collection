# Android Screen Recorder, Settings and Files

25 page templates, 150 named states, seeded Faker content, reusable Jinja control macros, app-specific layouts and a renderer adapter. No preview or common renderer implementation is included.

## Integration and running

Place this folder at `social_media/android_workspace` in your project. Install requirements.txt and your normal Playwright Chromium browser. From the project parent:

```bash
python -m social_media.android_workspace --samples 1 --viewports standard_android
python -m social_media.android_workspace --apps settings --pages settings_battery settings_privacy --samples 2 --viewports small_mobile tablet_portrait ultrawide
python -m social_media.android_workspace --pages recorder_setup --states entire_screen single_app show_touches --samples 1
```

For PyCharm, run run.py inside this folder after installation in the existing social_media project. Defaults are in config.py; no required CLI arguments. NUM_SAMPLES=1 renders all selected states. 25 pages × 6 states × 5 default viewports = 750 jobs before scroll captures. Concurrency defaults to four. Jobs complete per page/state before continuing, bounding retained data. Any failed job is reported and makes the final run fail.

`COMMON_RENDERER_MODULE` defaults to `social_media.common.all_common`. Change it if your render_page lives elsewhere. The adapter follows the supplied call shape using context_key='app_data' plus data/system/theme/viewport, paths, profiles and capture options. It imports your existing palette, dynamic system and viewport generators. It does not edit or duplicate all_common. Its exact compatibility with your actual shared implementation must be checked in your project. The retained --assets-dir CLI option is unused; replace the bundled assets or extend generate_data if needed.

## Coverage

| Family | Pages |
|---|---|
| Screen recording | Capture setup, app selector, active capture/countdown, recordings library, playback review |
| Settings | Home/search, network, Bluetooth, display, sound, battery, storage, apps, app info, security/privacy, notifications, about/update |
| Files | Browse, recents/grid, folders, search, file details, cleanup, Safe folder, Trash |

page_states.json is the authoritative state index. Long lists include 108 generated file records before privacy filtering, 24 installed apps, 24 notification-history entries and 15 networks. States alter controls and content: entire-screen vs single-app capture, audio/touch settings, countdown and stop notification, Wi-Fi/airplane/Data Saver, Bluetooth pairing, display/text/brightness, battery usage, permissions, notification history, selected files, image/document filters, sort, duplicate groups and private-folder gating.

Screen Recorder on stock Android is primarily a System UI capture flow, not a full independent media library. The library and review pages here are companion Files/media-viewer scenarios. No third-party pause/quality control is invented in the native capture flow. Compact app previews and recording frames are CSS miniatures of synthetic content, not actual recorded video. Play/pause and timeline positions are screenshot states only. Wider layouts are deliberate adaptations, not exact desktop Android screenshots.

Faker creates names, filenames, note content, notification bodies, network labels and device/account names with deterministic per-page/sample seeds. Device metadata, app names and UI vocabulary stay meaningful rather than random. All PINs, Wi-Fi data and pairing codes are synthetic. No real screen capture, pairing, account access, password validation, cleanup, file movement or setting changes occur. Safe folder HTML provides no security boundary.

Four local stock photos support Files image thumbnails; original URLs are in assets/media_sources.json. They are reused across a larger synthetic file library. Replace with your own licensed collection for more image diversity. Local Material Symbols font and licensing metadata are included. Icon names are checked against the bundled font's glyph names to avoid missing ligatures.

## Scrolling and ads

The right-side scroll indicator follows actual document position and hides if there is no overflow. Standard captures use 0/25/50/75/100%. Setup/review and modal states use 0%. Sheets scroll independently using native scrollbars; extend your renderer to scroll `.sheet-body` for deeper sheet captures. No deep-sheet captures are claimed by this adapter. Notifications are in document flow so they do not cover underlying labeled elements.

INCLUDE_SYNTHETIC_ADS=True places multiple fictional labeled ads in Files Browse, Recents, Search and Clean variants. These are augmentation variants, not claimed Files by Google inventory. Screen Recorder, Settings, Safe folder and Trash remain ad-free. Set False for reference-style captures.

## Annotation policy

- Text-only: annotate tight `.content` bounds.
- Icon + text without fill/outline: annotate combined `.content` bounds and retain icon.
- Filled/outlined: annotate full visible button and set data-button-bounds='visible'.
- Icon-only: annotate='false', data-annotate='false', no button class; keep separate icon.
- btn defaults to annotate=true and supports annotate=false.
- Glyph boxes are normally 22×22, status icons 16×16, with larger preview glyphs matching font size. Touch-target padding does not become icon annotation.
- Modal overlays/dialogs use data-occluder=false. Application ancestor uses data-annotation-skip=true when a sheet is open; the active dialog is outside that ancestor. Your extractor must honor ancestor suppression. Status icons are consequently skipped for modal states.
- app_bar labels cover the narrow toolbar or visible selection strip, not blank page space. Files has a bottom bar on phones and compact rail on larger viewports.
- Cards and child elements are intentional hierarchy labels, separated through big_components and small_elements profiles. Do not flatten both profiles if exclusive boxes are required.
- Radio choices map to checkbox to match your class vocabulary. Semantic IDs are readable seeds; scene.js adds page/state plus unique occurrence numbers. `window.androidWorkspaceDebug()` reports class, bounds and ancestor skip state.
- Static screen miniatures have no invented labels for every decorative line. CSS document pages can be annotated as images, recording frames as video; these classes describe their displayed UI role, not executable media assets.

## Verification

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
python tests/runner_smoke.py
```

StrictUndefined rendering passes for all 150 states. Static checks cover Faker reproducibility, button structure, modal suppression, private-file filtering, sorting, native surfaces without ads, font glyph availability and Python compilation. A mocked renderer exercises all 300 unique state/viewport jobs over two dummy viewports and checks the concurrency bound. It does not test your real common renderer. VALIDATION.json records the checks.

No previews or screenshots were created. Browser geometry, clipping, hit testing, annotation extraction and generated-theme contrast remain to be validated with your actual Playwright pipeline.
