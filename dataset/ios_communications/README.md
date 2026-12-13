# iOS Phone, Messages, Contacts and FaceTime

26 Jinja page entry templates, 156 named states, reusable controls and app-specific layouts, seeded Faker data, media assets, semantic annotations and a shared-renderer adapter. No preview or common renderer implementation is included.

## Integration

Place the folder at `social_media/ios_communications` in your existing project. Install requirements.txt and your usual Playwright Chromium runtime. Run from the project parent:

```bash
python -m social_media.ios_communications --samples 1 --viewports standard_iphone
python -m social_media.ios_communications --apps messages contacts --samples 2 --viewports small_mobile tablet_portrait ultrawide
python -m social_media.ios_communications --pages phone_calls phone_recents --states missed selected --samples 1
```

For PyCharm, run run.py after installation in the social_media project. No required CLI arguments. config.py holds samples, selected apps/pages/states, viewport names, worker count, scroll percentages, theme mode and promotion toggle. Defaults render every state for each sample, not one randomly chosen state. 26 × 6 × 5 default viewports = 780 jobs per sample before scroll captures. Concurrency is bounded at four, and failures are reported before a non-successful completion.

COMMON_RENDERER_MODULE defaults to social_media.common.all_common. Change that path if your render_page lives in another module. The adapter follows your supplied render_page call shape with context_key='app_data', page_data, system/theme/viewport, templates/output paths, annotation profiles and capture options. It imports generate_system_data(style='ios'), generate_accessible_theme(mode=...), and your viewport helpers. It does not alter or duplicate the common renderer. Exact integration with the actual shared modules remains to be checked in your repository. --assets-dir is retained for CLI compatibility but unused by this generator; replace the bundled media or extend generate_data when needed.

## Coverage

| Family | Screens |
|---|---|
| Phone | Unified Calls, Classic Recents, Favorites, Keypad, incoming/active call, Voicemail, Call details |
| Messages | Inbox, conversation, new message, group thread, shared attachments, filters, Recently Deleted |
| Contacts | Contact list/search, card, editor, lists, photo/poster, duplicate review |
| FaceTime | Recents, new call, link/waiting room, individual call, group call, video message |

page_states.json lists every state. Dense views include 144 generated contacts, 96 calls, 72 conversations, 96 chat messages and 60 shared-photo tiles. Large lists scroll; keypad and live-call mockups intentionally stay compact. States include call filtering, selection, Dual SIM choice, mute/audio route, voicemail playback/transcript, iMessage/SMS colors, draft keyboard, delivery failure, reactions, group replies/mentions, duplicate merging, posters, link invitations and waiting guests, camera off, screen sharing and poor connection.

The Phone pack explicitly supports researched Classic and Unified presentation rather than claiming all iPhones use one navigation. Wider layouts are deliberate dataset adaptations of iOS patterns, not claims of native iPhone apps on desktop. UI appearance blends familiar iOS elements and does not exactly reproduce a particular release or Apple Liquid Glass rendering. Initials stand in for most contact photos; stock portraits illustrate FaceTime participants/posters. Two stock portraits repeat across fictional participants; use your own licensed collection for greater identity diversity.

Faker generates people, companies, addresses, notes, voicemail transcripts and message text with deterministic page/sample seeds. Emails use example.test. Phone examples use the fictional 202-555-0100–0199 range (numbers repeat for the larger contact set). This is static state simulation: no real call, text, FaceTime room, audio playback, recording, contact editing, recovery or purchase occurs. Links use a nonfunctional .test domain. Video frames are still portraits, not playable video files. PIN/authentication and live accounts are not needed.

## Promotions

INCLUDE_SYNTHETIC_PROMOTIONS=True adds repeated, clearly labeled fictional business promotions to selected Messages views. Promotional conversations have fictional business names and opt-out text. This is augmentation of received/business content, not a claim that Apple's native Phone, Contacts or FaceTime apps contain banner ads. Those surfaces remain ad-free. Set False to omit the added promotional cards. No messages are actually sent and no opt-out action executes.

## Annotation rules

- Text-only buttons annotate a tight inline button-content span.
- Icon + text without a visible fill/outline annotate combined content bounds; icon is retained separately.
- Filled/outlined buttons annotate the visible control and expose data-button-bounds='visible'.
- Icon-only wrappers use annotate='false' and data-annotate='false', with no button class; the separate SVG icon remains.
- btn defaults to annotate=true and supports annotate=false.
- Original stroke SVG icons use fixed 22px boxes (16px system status). Touch padding does not enlarge icon bounds. No Android icon font or proprietary SF Symbols package is used.
- Dial keys are visible filled circular buttons; their complete visible shape is annotated.
- Text labels and decorative lines are not falsely marked as buttons. Contact index letters are actual tight navigation targets.
- Active modal sheets sit outside the application ancestor. That ancestor uses data-annotation-skip=true when a sheet is visible. Overlay and active dialog/bottom_sheet have data-occluder=false. Your extractor must honor ancestor suppression, including status/navigation/keyboard content.
- app_bar labels cover visible narrow toolbars; no full-page blank app_bar. Phone navigation is a bottom bar on phones and compact rail on larger layouts. There are intentionally different component and small-element hierarchy profiles.
- SVG child paths are not separately labeled. Participant stills inside a video region do not get a duplicate full-size image annotation. Shared Photos attachments are labeled image. Cards and their controls remain a hierarchy by design.
- Fixed composer/keyboard surfaces use data-occluder=true and have reserved bottom content padding. Notification banners live in document flow to avoid covering another labeled surface.
- Radio choices map to checkbox in your class vocabulary. data-semantic seeds are readable; scene.js adds page/state and a unique occurrence suffix. window.iosCommunicationsDebug() returns class, bounds and ancestor skip state.

## Scrolling and validation

The right-side scrollbar indicator follows actual document scrolling and hides on non-overflowing pages. Standard capture percentages are 0/25/50/75/100. Keypad, individual calls, video messages and modal states use 0%. Independent sheet-body scrolling is supported in CSS; extend your common renderer to scroll .sheet-body if you want deep modal captures. No such extra captures are claimed by the current adapter. Message composer and draft keyboard stay fixed; long threads are captured at multiple document positions rather than auto-jumping to the latest message.

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
python tests/runner_smoke.py
```

StrictUndefined rendering passes for all 156 states. Checks cover Faker reproducibility, SVG path presence, button policy, modal suppression, Classic/Unified tab counts, composer occluder flags and Python compilation. A mocked runner exercises 312 unique state/viewport jobs (two dummy viewports) and the concurrency bound. It does not validate the real common renderer. See VALIDATION.json for recorded results.

No previews or screenshots were created. Browser geometry, hit testing, clipping, real annotation extraction and generated-theme contrast still require your actual Playwright validation. Source notes and media provenance are bundled in RESEARCH.md and assets/media_sources.json.

## CSS rendering correction

The original stylesheet was missing the closing brace of :root, which swallowed later layout rules and produced unstyled pages with giant SVG icons. The block is now closed explicitly in this revision. Icons also carry width/height fallback attributes. Run `python tests/validate_css.py` to parse the rendered stylesheet, check independent layout selectors and confirm the original missing-brace defect is rejected. Your common renderer does not need modification. Replace the entire old package/template directory so the corrected style.css is used.

Optional actual-browser verification on your rendering host: `python tests/browser_styles.py` (or `--executable-path /path/to/chrome`). It checks computed status-bar/icon sizes, body font and modal containment at 320×568, 390×844 and 1366×768. It does not save screenshots. This browser check was not run successfully on the build host: the system Chromium wrapper had no binary and the browser download endpoint returned HTTP 403.
