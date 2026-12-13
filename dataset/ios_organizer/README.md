# iOS Settings, Reminders, Notes and Find My

28 page entry templates and 168 named states, with seeded Faker data, original SVG controls, local photo attachments, reusable components and a renderer adapter. No preview or common renderer implementation is included.

## Integration

Place the folder at `social_media/ios_organizer` in your existing project. Install requirements.txt and your normal Playwright Chromium browser. Run from the project parent:

```bash
python -m social_media.ios_organizer --samples 1 --viewports standard_iphone
python -m social_media.ios_organizer --apps reminders notes --samples 2 --viewports small_mobile tablet_portrait ultrawide
python -m social_media.ios_organizer --pages findmy_devices --states overview offline no_location sound_playing --samples 1
```

For PyCharm, run run.py after placing the folder in social_media. No required command-line arguments. config.py contains sample count, pages/states, worker limit, viewport names, themes, scroll positions, profiles and promotion toggle. One sample renders every selected state. Default 28 × 6 × 5 viewports = 840 jobs before scroll captures. Four concurrent workers are allowed. Rendering is bounded per state, and failed jobs cause a final error after reporting their details.

COMMON_RENDERER_MODULE defaults to social_media.common.all_common. Change it if your actual render_page lives elsewhere. The adapter follows the supplied call shape with context_key='app_data', page data, system/theme/viewport, paths, profiles and capture flags. It imports your existing generate_system_data(style='ios'), generate_accessible_theme(mode=...) and viewport helpers. It does not modify or duplicate all_common. Verify compatibility with your exact shared implementation in your repository. The retained --assets-dir CLI option is unused; replace bundled photos or extend generate_data for your own media collection.

## Coverage and design

| App | Pages |
|---|---|
| Settings | Home/search, Wi-Fi, Bluetooth, battery, Screen Time, privacy/permissions, storage |
| Reminders | Home/Smart Lists, sectioned list, Today, Scheduled/calendar, details, columns, Completed |
| Notes | Folders, list/gallery, rich note/table, checklist, attachment browser/scan, tags/Smart Folder, locked note |
| Find My | People, Devices, Items, device details, Find Nearby, Lost Mode, Me/sharing |

page_states.json is the authoritative registry. Screens have purpose-specific layouts: grouped settings and activity bars; checkbox circles, sections and subtasks; a horizontally scrollable column board; long note documents with a table, images and formatting controls; photo grids and scan previews; custom map graphics with markers, device panels, offline/no-location conditions and an illustrative ranging view. Dense data includes 100 reminders, 80 notes, 24 people, eight devices and eight items. Phone-sized and wider layouts differ intentionally; desktop/tablet layouts are dataset adaptations, not exact Apple platform screenshots.

Faker generates personal names, reminder titles, paragraphs, note snippets, network labels and demo account names using deterministic per-page/sample seeds. UI vocabulary and device types stay fixed. The reference instant is December 6, 2026. The Scheduled mini-calendar uses Python calendar for correct weekday alignment. Screen Time totals use the same sample app minutes as the activity list. Four stock photos repeat across a larger synthetic attachment collection; provenance is in assets/media_sources.json. Use your own licensed collection for more visual diversity.

This is a screenshot state pack. No real setting, reminder, note, location share, hardware pairing, device sound, lost-mode change or erase action executes. Maps are original SVG diagrams of a fictional area, not live maps or routes. Find Nearby distances are invented and explicitly labeled illustrative. All emails and device/contact values are synthetic. Password fields do not validate credentials. Locked Notes is a visual gate, not secure storage.

## Privacy and realistic state constraints

Locked sample notes have no tags or attachments. Locked/relocked/error screens do not render their body, images or tags. Ordinary note cards may show a locked title and lock glyph but not their content. Notes with tags/photo attachments remain separate examples. Find My no-location states suppress location pins rather than invent a current location. Offline states can show a last-known demo location. Turning off Share My Location does not hide the user's own map dot. Settings permissions and Find My location states are per-screen scenarios, not a globally synchronized device model.

Reminders priority sorting changes order within generated sections; completed and scheduled views filter the task data. Selected states expose selection indicators. iCloud/Notes/Find My capabilities depend on account, OS, region, device and accessory support. No universal feature availability or exact release fidelity is claimed.

## Advertisement variants

INCLUDE_SYNTHETIC_PROMOTIONS=True adds multiple clearly labeled sponsored demo cards to Notes List/Editor and Reminders Home. These are synthetic dataset variants or saved promotional content, not asserted native Apple ad inventory. Settings, Find My, locked notes and device/security dialogs remain ad-free. Set False for reference-style captures. No offer links are live.

## Annotation contract

- Text-only buttons: tight inline button-content bounds.
- Icon + text without visible fill/outline: combined content bounds as button, with a separate icon.
- Filled/outline: complete visible control, data-button-bounds='visible'.
- Icon-only wrappers: annotate='false', data-annotate='false', no button class; retain the SVG icon. btn defaults to annotate=true and supports annotate=false.
- Most glyphs use 22px boxes, with smaller system icons. Touch-target padding is excluded from icon bounds. Original SVG paths avoid external icon-font dependencies and redistributed SF Symbols assets.
- Task completion controls and native radio choices use checkbox. Switches, chips, sliders, badges and selection indicators remain separate classes.
- Map graphics are map; map markers are separate avatar/icon/selection_indicator elements. Background roads and labels have no invented button annotations. Photo and scan attachments are image. Notes table bounds are a section around the actual rendered table.
- App bars cover visible narrow toolbars/selection regions, not full blank pages. Find My has a bottom bar on phones and compact rail on large viewports. The note editing toolbar and formatting panel reserve document space and are marked occluders.
- Modal overlays/dialogs/bottom sheets have data-occluder=false. When a modal opens, the application ancestor is data-annotation-skip=true; the active sheet is outside that ancestor. Your extractor must honor ancestor suppression, including status/navigation/formatting controls.
- Notification cards occupy document flow rather than covering another labeled surface. Parent/child component containment is intentional across big_components and small_elements profiles; avoid flattening them if you need exclusive boxes.
- data-semantic seeds are readable. scene.js prefixes them with page/state plus a unique occurrence suffix. window.iosOrganizerDebug() reports class, semantic, bounds and ancestor skip state.

## Scrolling and validation

The right-side scroll thumb and percentage derive from actual document scroll and hide when no overflow exists. Standard captures use 0/25/50/75/100. Find Nearby/Lost Mode and modal states use 0%. Sheets, column boards and note tables also have independent scrolling. Extend your renderer to scroll .sheet-body, .board-scroll or .table-scroll for additional inner/horizontal captures; this adapter only schedules document scroll positions. Find My map and panel are arranged in document flow so captures can reach all long-list content without a permanently covering map layer.

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
python tests/runner_smoke.py
```

StrictUndefined rendering passes for all 168 states. Checks cover seeded Faker, button structure, SVG paths, modal suppression, locked-note restrictions, no-location pin suppression and Python compilation. A content comparison checks that non-dialog/non-notification states within each page produce different main DOM markup. This is a structural diversity check, not a perceptual screenshot similarity score. A mocked renderer exercises all 336 unique state/viewport jobs over two dummy viewports and bounded concurrency. See VALIDATION.json.

No preview or screenshots were created. Chromium failed to launch on the build host, so browser geometry, clipping, hit testing, generated-theme contrast and real annotation extraction remain to be validated with your actual Playwright pipeline.

## CSS rendering correction

The original stylesheet was missing the closing brace of :root, which swallowed later layout rules and produced unstyled pages with giant SVG icons. The block is now closed explicitly in this revision. Icons also carry width/height fallback attributes. Run `python tests/validate_css.py` to parse the rendered stylesheet, check independent layout selectors and confirm the original missing-brace defect is rejected. Your common renderer does not need modification. Replace the entire old package/template directory so the corrected style.css is used.

Optional actual-browser verification on your rendering host: `python tests/browser_styles.py` (or `--executable-path /path/to/chrome`). It checks computed status-bar/icon sizes, body font and modal containment at 320×568, 390×844 and 1366×768. It does not save screenshots. This browser check was not run successfully on the build host: the system Chromium wrapper had no binary and the browser download endpoint returned HTTP 403.
