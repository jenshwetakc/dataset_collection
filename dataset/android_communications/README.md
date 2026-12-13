# Android Phone + Messages simulator

22 screen types and 142 states, researched from Phone by Google and Google Messages. Includes Android status/navigation chrome, distinct calling and messaging layouts, adaptive two-pane views, Faker data, media attachments, notifications, selected states and visible scroll positions.

No preview or common renderer is included. `RESEARCH.md` maps the official sources to the implemented workflows. `page_states.json` is the screen/state index.

## Integration

Place `android_communications/` under your existing `social_media/` package and retain the shared modules you already use.

```bash
pip install -r social_media/android_communications/requirements.txt
python -m social_media.android_communications --apps phone messages --pages all --samples 1 --viewports small_mobile standard_android tablet_portrait
python -m social_media.android_communications --apps phone --samples 2 --viewports small_mobile ultrawide
python -m social_media.android_communications --apps messages --pages messages_conversation --states rcs_chat sms_chat send_failed --samples 1 --viewports standard_android
```

`config.py` centralizes apps, pages, states, samples, viewports, four workers, theme, accent seed, annotation profiles and scroll positions. One sample renders ALL selected states. More samples repeat the entire sweep with different seeded synthetic content. Each screen shares one output folder across its states; filenames include the state.

The runner calls your existing `social_media.common.all_common.render_page`. Change `COMMON_RENDERER_MODULE` if its module path differs. Your shared palette generator, Android system generator, viewport registry and class configuration are external dependencies.

## Phone screens

Home and favorites, keypad, call history, contact details, contact picker, incoming call, active call, visual voicemail, Call Screen, calling settings and blocked numbers. States include missed calls, dialed numbers, SIM selection, spam warnings, mute/speaker/hold, playback/transcript, selected contacts and confirmation sheets.

## Messages screens

Inbox, personal conversation, group thread, new conversation, search, media, archived, spam/blocked, business conversation, conversation details and RCS settings. States include unread and multiselect, SMS/RCS/MMS differences, typing, pending/failed sending, reactions, scheduling, group membership, attachment selection, unsubscribe and RCS connection preferences.

## Faker and media

Faker and a deterministic local seed generate contacts, account details, companies, message text, call/voicemail scenarios and promotional content. Repeating a page/sample index reproduces its data. Different sample indexes produce new data.

Default sizes: 72 contacts, 86 calls, 64 inbox threads, 64 personal-thread messages, 32 voicemails and 8 business offer cards. State filters may reduce those counts. Photo grids reuse six bundled stock photos across a long illustrative history; video states show simulated thumbnails, not playable video files.

Pass `--assets-dir /my/photos` to replace bundled attachment imagery. Supported files: JPG, JPEG, PNG, WEBP. At most 12 are loaded per page dataset. Data URI conversion is cached. All bundled images and the icon font are local, so no asset network access is needed at capture time.

Business promotions are fictional business-message content. The native calling UI and personal threads do not contain inserted marketing banners. Business chats do not show an E2EE lock; text-only SMS scenes do not show RCS photo, voice-note or read-receipt UI.

## Annotation policy

- Text-only buttons label their compact text span.
- Icon + text without a visible container labels the compact combined span as button and preserves its icon.
- Filled/outlined controls label their complete visible bounds.
- Icon-only wrappers never get a button label. The wrapper calls use `annotate=false`, and the small icon remains labeled. Circular call icon controls follow the same rule.
- Filled numeric dial keys are buttons. Native checkboxes/radios/switches, audio sliders and progress waveforms have explicit classes.
- A modal sheet skips the entire underlying app shell, including the app bar, status bar, fixed composer and bottom navigation. Sheet/overlay occluder flags are false. Notification rows do not add redundant nested card labels.
- Fixed bottom bars/composers use occluder flags on normal screens so the shared extractor can clip content behind them.

The main document scrolls for list/history/conversation captures. The long right-hand thumb and percent follow actual window position. The fixed composer stays visible while scrolling a conversation. Popup bodies have a separate thumb and native scroll handling; popup captures use [0]. Your current common renderer does not automatically sweep inner sheet bodies or horizontal areas.

## Semantic debugging

`scene.js` assigns final scoped IDs before capture, for example:

```
phone_history/entry_expanded/call_history/history_2_call_001/icon/direction/01
messages_conversation/rcs_chat/message_stream/message_004/image/attachment_photo/01
messages_inbox/notifications_sheet/popup/notice_1/icon/notification_icon/01
```

Every node has a static semantic seed; the script combines page/state, region scopes, class, seed and repeat index to avoid duplicate IDs. Your existing extractor can save the final semantic field to JSON.

```javascript
window.androidCommunicationsDebug()
```

This returns class, scoped ID, raw CSS bounds, parent ID, skip/hidden state and duplicate IDs. It does not replace your shared renderer's ancestor clipping or point-based visibility test. `window.androidCommunicationsReady` must be true.

Optional JSON export:

```bash
python -m social_media.android_communications.debug --page messages_inbox --state notifications_sheet --viewport small_mobile --output notifications_debug.json
```

## Checks and limits

```bash
pip install -r social_media/android_communications/requirements-dev.txt
python social_media/android_communications/tests/validate_templates.py
```

All 142 states are checked with StrictUndefined, plus source syntax, six image decodes, deterministic/varying Faker data, annotation seeds, icon-only labels, popup skip markup and channel-specific messaging rules. Browser launch was blocked in the build environment; pixel appearance, geometry and final extraction with your external common renderer remain unverified. `validation.json` records actual checks.

These are predefined screenshot scenarios, not a working telephony or messaging client. No calls, messages or reports are sent. Wide-screen and some account/permission flows are illustrative adaptations. No generated preview is packaged.
