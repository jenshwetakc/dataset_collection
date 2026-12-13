# Android System UI, Downloads and Package Installer

24 Jinja2 page entry templates, 144 named states, seeded Faker data, reusable app-specific layouts and shared control macros. No preview and no common renderer implementation are included.

## Install and run

Place the folder at `social_media/android_platform` in your project. Install requirements.txt and your normal Playwright Chromium browser. Run from the project parent:

```bash
python -m social_media.android_platform --samples 1 --viewports standard_android
python -m social_media.android_platform --apps system --pages system_notifications system_quick_settings --samples 2 --viewports small_mobile tablet_portrait ultrawide
python -m social_media.android_platform --apps installer --pages installer_result --states success incompatible storage_failure --viewports standard_android
```

For PyCharm, run `run.py` inside this folder after placing it in your existing social_media project. Defaults live in config.py; no required command-line arguments. NUM_SAMPLES=1 covers every selected state, not a random state. The default five viewports and 144 states create 720 renderer jobs per sample before scroll captures. Concurrency is bounded at four. Exceptions are reported and the final run fails if any render job failed.

`COMMON_RENDERER_MODULE` defaults to `social_media.common.all_common`; change it to your actual shared render_page module if different. The adapter follows your renderer example, with context_key='app_data', page_data, system/theme/viewport, template/output directories, profiles and capture flags. Shared palette, dynamic system and viewport generators are imported from your project. Their actual source and class registry were not attached, so verify this adapter against your precise interfaces. `--assets-dir` is retained for compatibility but unused: the pack needs no photography. Local Material Symbols font and licensing metadata are bundled.

## Screens and states

The authoritative registry is page_states.json.

| Family | Screens |
|---|---|
| System UI | Notification shade, Quick Settings, tile editor, lockscreen, power menu, volume panel, sharesheet, recents, runtime permission |
| Downloads | File list, file grid, active transfers, search, file details, Trash, storage review |
| Installer | Install confirmation, progress, results, source access, update, uninstall, verification, package details |

States include expanded notifications, hidden private content, Wi-Fi off, airplane mode, brightness, media playback, reordered/added tiles, lockscreen charging, precise/approximate location, selected files, sorted/filtered views, download pause/failure/completion, permission/source restrictions, installation failures, update conflicts and uninstall choices. Native prompts remain compact. Dense lists carry 36 notifications, 96 file records, 24 transfers and multiple advertisements where appropriate. File types get document/media glyphs instead of unrelated stock images. Version, size and source metadata are intentionally fictional.

Faker creates names, notification text, filenames, contact names, network labels and publisher labels with a deterministic page/sample seed. UI/security terminology stays fixed. Synthetic examples use reserved `.test` domains. No real APK, install, uninstallation, permission change, credential check, emergency call, network scan or live device action occurs. Progress bars depict static states. Recents are CSS miniatures of synthetic content, not real app screenshots. Tablet/desktop layouts are deliberate dataset adaptations; this is not a pixel-identical OS release.

## Scrolling and notifications

The visible right-side scrollbar indicator follows actual window scroll and hides when the document does not overflow. Standard captures use 0/25/50/75/100%. Native prompts and modal states use 0%. Sheets have their own native scrollbar. For deeper sheet captures, extend your common renderer to scroll `.sheet-body`; this adapter does not do so automatically. Recents can scroll horizontally; the shared document-scroll workflow does not automatically capture horizontal positions. Heads-up notifications live in document flow, avoiding unwanted label occlusion over another surface.

## Annotation contract

- Text buttons: tight inline content bounds.
- Icon + text: combined content bounds as button, plus separate icon.
- Filled/outline: full visible button bounds, data-button-bounds='visible'.
- Icon-only: literal annotate='false', data-annotate='false', no button class; icon retained.
- btn defaults to annotate=true and supports annotate=false.
- Typical glyph boxes are 22px, system status 16px, and intentionally enlarged previews use a matching larger font size without touch-target padding.
- Native Quick Settings tiles and share contact cards annotate their entire filled visible control. Unfilled text button touch padding is excluded.
- Modal overlay and dialog have data-occluder=false. Opening a sheet marks the entire application ancestor data-annotation-skip=true; the active dialog is outside that ancestor. Status is also skipped when a primary security prompt is shown. Your extractor must support ancestor suppression.
- Navigation bars are annotated over their visible surface; desktop Downloads navigation is a compact rail rather than a full-page container. The app toolbar is a separate narrow app_bar. Cards/dialogs and their child elements intentionally belong to different hierarchy profiles.
- Native radio inputs map to checkbox in the existing class vocabulary. No invented radio_button class is required.
- data-semantic seeds are readable. scene.js adds page/state and a unique occurrence suffix. `window.androidPlatformDebug()` reports class, bounds, semantics and ancestor suppression for debugging.

## Advertisement variants

INCLUDE_SYNTHETIC_ADS=True adds multiple clearly labeled fictional ads only to download list/grid/search/storage screens. Android's native System UI and Package Installer are kept free of ads. Set the flag False for reference-style Downloads captures. These ads represent synthetic third-party download-manager variants and are not attributed to Files by Google or AOSP.

## Verification

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
python tests/runner_smoke.py
```

StrictUndefined renders all 144 states. Tests check Faker reproducibility, button structure, modal suppression, file filtering/sorting, security surfaces remaining ad-free, and Python compilation. A mocked runner checks all 288 page/state/viewport jobs for one sample over two dummy viewports and bounded concurrency. It does not validate the real common renderer. VALIDATION.json records these results.

No preview or screenshots were created. Browser geometry, hit-testing, clipping, actual annotation extraction and generated-theme contrast require validation with your normal Playwright pipeline. Do not treat static tests as a visual certification.
