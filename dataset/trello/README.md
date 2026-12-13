# Trello-style annotated screenshot scenarios

20 page types × 7 states = 140 scenarios. Each surface has three normal variants, one scrolled state, and three popup variants. This is an offline, original approximation for GUI screenshot datasets. Workspace members, tasks, plans, prices, integrations, ads and activity are fictional.

## Files and integration

Each page has its own Jinja entry point under `templates/`, backed by common presentation partials. The package includes generator, local SVG artwork, font/license, thin runner, tests and actual validation reports. There are no previews, screenshots, capture output, or common renderer files.

Place this directory at `social_media/trello_simulator` beside your existing `social_media/common`. Install `requirements.txt` and your usual Playwright Chromium. The runner calls your existing `all_common.render_page`, media-root, palette, system and viewport utilities.

```bash
python -m social_media.trello_simulator.renderers.runner --page all --samples 1 --workers 4 --no-visualizations
python -m social_media.trello_simulator.renderers.runner --page board --states all_cards selected dragging scrolled card_dialog --viewports small_mobile laptop --no-visualizations
python -m social_media.trello_simulator.renderers.runner --page all --samples 3 --theme dark --assets-dir /path/to/assets/trello --no-visualizations
```

By default every state runs for every selected page and sample. Increasing samples keeps the full state sweep. Optional card/board photographs can be supplied under `covers/` in the asset root (PNG/JPG/JPEG/WebP); original abstract SVG covers provide an offline fallback.

## Browser and scrolling

Five Chrome tabs are simulated in the HTML. Trello is active in the second tab. The strip brings the second tab into view on narrow widths and on resize. This does not open a real Chrome session or require a logged-in Trello account.

Normal pages are captured at [0,25,50,75,100] scroll percentages. Named scrolled scenes use 42% document scroll; popup scenes use the top. The board also scrolls horizontally in its scrolled state, revealing later columns. Horizontal board, table and timeline containers are intentionally scrollable without overflowing the document.

The board has six lists with eight cards each. Selected scenes highlight a card, a board, rows or a day. The dragging scene includes a rotated card and a drop placeholder. It is a frozen screenshot scenario, not a live drag-and-drop implementation.

The simulated pointer is an SVG labeled `icon`, separate from the native OS cursor. It has different positions for ordinary, selected, dragging and popup scenes. Notification cards/toasts and bottom navigation are independently annotated.

## Pages

Boards, workspace overview, six-list board, card detail, Inbox, Planner, calendar, table, dashboard, timeline, templates, search, members, activity, automation, Power-Ups, settings, billing, notifications and help. See `STATES.md` for selected workflows. This is broad scenario coverage rather than every feature of real Trello.

Each page has at least two promotions visibly labeled as sample advertisements. The footer includes Trello-inspired branding and app-store logo badges.

## Annotation contract

- Plain text controls label the inner text content, excluding wrapper padding.
- Plain icon-and-text controls label combined inner bounds as `button` and retain the nested `icon`.
- Filled or outlined controls label their complete visible surface.
- Icon-only wrappers use `data-annotate="false"` and have no button annotation; the fitted SVG glyph remains annotated.
- Labels, due-date/comment/checklist glyphs, card covers, avatars, checkboxes, switches, progress, inputs, search, tabs, selected indicators, cards, lists, sections, bars, dialogs and bottom sheets use the existing registry classes.
- Popup overlays/containers use `data-occluder="false"`. The status bar is skipped. Modal/menu backgrounds are skipped; nonmodal cookie banners retain eligible background annotations.
- Tall popups scroll internally, keeping the header and close control reachable. Offscreen content requires internal scrolling before visible extraction.

The controls are deterministic scenario content: they do not send invitations, change real boards, run automations, connect services, or process payments.

## Verification

`tests/validate.py` renders every state under both reference themes at seven viewport sizes. It checks document/popup bounds, button rules, glyph aspect ratios, active second tab, label classes, ads and pointer presence.

`tests/extractor_check.py` uses your shared extractor to verify representative exports and checks normal/scrolled board positions at mobile and desktop widths. Put the parent of `social_media` on PYTHONPATH.

```bash
python tests/validate.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/extractor_check.py --browser /path/to/chromium
```

The reports record actual checks. Layout tests use a deterministic macOS-style system-bar fixture and Chromium, not pixel comparison with the real service. They do not establish exhaustive correctness of every exported box. Clipped/offscreen elements remain subject to your shared visibility rules.

Workflow references: [Trello navigation](https://support.atlassian.com/trello/docs/navigation-in-trello/), [Inbox](https://support.atlassian.com/trello/docs/trello-inbox/), [Planner](https://support.atlassian.com/trello/docs/trello-planner/), [Automation](https://support.atlassian.com/trello/docs/automation-overview/).
