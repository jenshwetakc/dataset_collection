# iOS Voice Memos, Wallet and Shortcuts

24 page entry templates, 144 named states, seeded Faker content, original SVG controls, reusable components and a shared-renderer adapter. App layouts are specific to recording/editing, cards/passes, and visual automation workflows. No preview or common renderer implementation is included.

## Run in your project

Place this folder at `social_media/ios_productivity`. Install requirements.txt and your usual Playwright Chromium browser. From the project parent:

```bash
python -m social_media.ios_productivity --samples 1 --viewports standard_iphone
python -m social_media.ios_productivity --apps memos shortcuts --samples 2 --viewports small_mobile tablet_portrait ultrawide
python -m social_media.ios_productivity --pages shortcuts_editor --states overview selected_action variable_selected if_expanded reordered --samples 1
```

For PyCharm, run run.py after placing the package under social_media. Defaults are in config.py and no CLI arguments are required. NUM_SAMPLES=1 renders all selected states. Default 24 pages × 6 states × 5 viewports = 720 renderer jobs before scroll captures. Four concurrent workers are allowed. Jobs are bounded per state and failures are reported before the run fails.

COMMON_RENDERER_MODULE defaults to `social_media.common.all_common`; change this path if your actual render_page module differs. The adapter follows your example call signature with context_key='app_data', page data, system/theme/viewport, paths, profiles, scroll/capture flags and visualizations. It imports generate_system_data(style='ios'), generate_accessible_theme(mode=...) and your viewport helpers. No common renderer is copied or modified. Validate its exact integration in your repository, since the actual shared implementation is not bundled. The retained --assets-dir option is unused because all visual media here is drawn in HTML/SVG/CSS.

## Screen coverage

| App | Pages |
|---|---|
| Voice Memos | All Recordings, folders, live recording, playback, trim/replace editor, transcript, Recently Deleted |
| Wallet | Card stack, card activity, transactions, transaction detail, passes, boarding pass, add-card flow, payment confirmation |
| Shortcuts | Shortcut collection, folders, workflow editor, action browser, automation list, trigger editor, Gallery, shortcut details, run flow |

page_states.json is the authoritative index. Dense data includes 84 memo records before deletion filtering, 35 transcript segments for the main sample recording, 100 transactions, 24 passes, 60 shortcuts, a distinct 44-action browser catalog, 30 automations and a 16-step workflow. Names, memo titles, merchant labels, transcript text and descriptive content come from deterministically seeded Faker. UI action names and security wording stay meaningful and fixed.

Design details include synthetic waveform bars, playback progress, yellow trim handles, red recording controls, connected-account spending bars, exposed card-stack bands, loyalty/event pass tiles, a boarding-pass route and DEMO barcode, colored shortcut tiles, variable chips, nested conditional/repeat action blocks, action search, time/day selectors and automation thresholds. Selected, loading/running, paused, error, progress, permission and notification states are represented. Native recording/payment screens remain appropriately compact rather than filling them with fake list content. Tablet/desktop layouts are deliberate adaptations, not claims that an iPhone app looks exactly this way at every viewport.

This is screenshot-oriented simulation, not a functional recording, financial or automation application. Audio waveforms are seeded synthetic amplitudes with no audio file. Transcripts are fictional, not speech recognition output. Card numbers are masked labels only; no complete payment-card number, real credential or verification code is generated. Payments never execute, workflows never access apps and permissions never change. Card issuers and loyalty offers are fictional. The sample boarding barcode has a visible DEMO overlay and is not valid for travel. The amount and spending chart use the same synthetic integer-cent records; no live balances are fetched.

## Ads and availability

INCLUDE_SYNTHETIC_OFFERS=True shows multiple issuer-style fictional offers in Wallet Home/Passes and featured publisher collections in Shortcuts Gallery. They are explicitly labeled augmentation content. Voice Memos and payment confirmations remain ad-free. Gallery collections are presented as featured/curated content, not asserted native third-party ad inventory. Set the toggle False for reference-style captures.

Supported Wallet details depend on issuer, card, region and account connectivity. The connected-account chart is shown only in the connected state; it is not claimed for every card. Voice transcription and advanced automation choices also depend on platform capabilities. No premium banking feature, device-specific authentication flow or universal transcription support is asserted. See RESEARCH.md.

## Annotation policy

- Text-only buttons: tight inline button-content bounds.
- Icon + text without visible fill/outline: combined button-content bounds, plus separate icon.
- Filled/outlined buttons: complete visible shape with data-button-bounds='visible'.
- Icon-only wrappers: annotate='false', data-annotate='false', no button class; keep the SVG icon.
- btn defaults to annotate=true and supports annotate=false. Icons are original stroke SVGs, normally in 22px boxes (16px status), without touch-target padding being labeled as an icon.
- The real visible circular record control is a button, including its red fill. Waveform regions are annotated as image; individual bars are decorative. Trim handles are selection_indicator, independent from the waveform.
- Background Wallet cards are clipped into exposed bands. Only the exposed wrapper band has a card annotation; its full-size hidden child card annotation is disabled. The foreground card is labeled over its actual full visible shape. This avoids full-size overlapping background-card labels.
- Workflow action cards have their own bounds. Variables are chips, icons are separate. Connecting lines and nesting guides have no invented button labels.
- Modal overlay and active dialog/bottom_sheet use data-occluder=false. The application ancestor uses data-annotation-skip=true while a sheet is visible. The active sheet is outside that ancestor. Your extractor must honor ancestor suppression, including status/navigation/docks.
- Toolbars are narrow app_bar regions. Fixed recording/transcript/editor docks and navigation bars are visible labeled surfaces with data-occluder=true and reserved document padding. No full-page empty app_bar is labeled.
- Component and small-element profiles describe different hierarchy levels. Some parent/child containment is intentional; do not flatten profiles if you need exclusive boxes.
- Radio inputs map to checkbox to match the existing vocabulary. Static prose is not falsely labeled as a button. Dynamic semantic IDs are readable page/state/seed/occurrence values. window.iosProductivityDebug() returns bounds, classes and ancestor-suppression flags.

## Scrolling and checks

The visible right-side indicator derives its thumb and percentage from actual document scroll and hides when the document does not overflow. Standard capture percentages: 0/25/50/75/100. Recording, playback, trim, add-card/payment and modal states capture at 0%. Shortcuts workflows, transcripts and history lists scroll. Sheets have independent native scrolling; extend your renderer to scroll .sheet-body for deeper modal captures. The adapter does not claim to do that automatically.

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
python tests/runner_smoke.py
```

All 144 states render with StrictUndefined. Checks cover Faker reproducibility, button structure, SVG paths, modal suppression, exposed card annotation structure, transaction filters, chart totals, 16-action workflow structure and Python compilation. A mocked shared renderer checks all 288 unique state/viewport jobs for one sample over two dummy viewports and bounded concurrency. This is not a real common-renderer integration test. VALIDATION.json records the results.

No previews or screenshots were created. Browser geometry, clipping, hit testing, final annotation extraction and generated-theme contrast still need validation through your actual Playwright pipeline.

## CSS rendering correction

The original stylesheet was missing the closing brace of :root, which swallowed later layout rules and produced unstyled pages with giant SVG icons. The block is now closed explicitly in this revision. Icons also carry width/height fallback attributes. Run `python tests/validate_css.py` to parse the rendered stylesheet, check independent layout selectors and confirm the original missing-brace defect is rejected. Your common renderer does not need modification. Replace the entire old package/template directory so the corrected style.css is used.

Optional actual-browser verification on your rendering host: `python tests/browser_styles.py` (or `--executable-path /path/to/chrome`). It checks computed status-bar/icon sizes, body font and modal containment at 320×568, 390×844 and 1366×768. It does not save screenshots. This browser check was not run successfully on the build host: the system Chromium wrapper had no binary and the browser download endpoint returned HTTP 403.
