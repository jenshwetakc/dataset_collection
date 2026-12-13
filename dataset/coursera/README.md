# Coursera-style annotated screenshot scenarios

20 populated page types × 7 states = 140 scenarios, with 47 distinct popup types. Each page has three normal variants, a scrolled variant, and three popup variants. This is an original, offline GUI dataset simulation. Courses, partners, learners, credentials, ratings, ads, prices, and academic records are fictional.

## Files and integration

Every page has a Jinja entry point under `templates/`. The package contains presentation partials, generator, local font/license, original SVG course illustrations, a thin runner, validation scripts and reports. There are no previews, screenshots, generated capture output, or common renderer files.

Place this directory at `social_media/coursera_simulator`, beside your existing `social_media/common`. The runner uses your existing `all_common.render_page`, palette generator, system-bar generator, media root and viewport utilities.

```bash
python -m social_media.coursera_simulator.renderers.runner --page all --samples 1 --workers 4 --no-visualizations
python -m social_media.coursera_simulator.renderers.runner --page quiz --states ready selected feedback scrolled submit_dialog --viewports small_mobile laptop --no-visualizations
python -m social_media.coursera_simulator.renderers.runner --page all --samples 3 --theme dark --assets-dir /path/to/assets/coursera --no-visualizations
```

All states are selected by default for each page and each sample. More samples repeat the complete state sweep. Optional thumbnail photos go under `courses/` inside the supplied asset root. PNG, JPG, JPEG and WebP are supported; original inline SVG illustrations are the offline fallback.

The runner captures ordinary pages at [0,25,50,75,100] percent scroll, named scrolled states at 45%, and popups at the top. HTML state initialization also resets ordinary states to 0% and scrolled states to 45%. The left-hand scroll rail reads the actual document position, updating its label, fill and ARIA value on scroll, resize and content size changes. It is annotated as a section, progress bar, and percentage badge, outside skipped modal backgrounds. It measures document scrolling; a popup’s internal scroll is separate.

## Browser frame and state details

A simulated Google Chrome frame contains six open tabs. Coursera is active in the fifth tab; the tab strip scrolls to keep that tab visible on narrow widths. This does not open real Chrome tabs or require a signed-in account.

States include selected course cards, checked quiz responses, quiz feedback, submitted projects, notebook execution output, filtered grades, bookmarks, certificates, notifications and saved preferences. The mouse pointer is an explicit SVG labeled `icon`. It remains visible in captures and is not a native OS cursor.

Catalog, course overview, specialization, degree discovery, personal learning, video/transcript, reading/highlights, quizzes, projects, labs, grades, notes, discussions, accomplishments, career resources, billing, settings, and support pages are included. Each contains at least two labeled fictional advertisements. The footer includes Coursera-style branding and annotated app-store marks.

The controls represent deterministic screenshot states; they do not process payments, submit coursework, enroll learners, install anything, or send messages.

## Annotation contract

- Plain text buttons label the inner text bounds, excluding click-target padding.
- Plain icon-and-text buttons label the combined inner content as `button`, retaining the separate `icon`.
- Filled and outlined buttons label the entire visible surface.
- Icon-only wrappers explicitly use `data-annotate="false"` and have no button annotation. Their SVG glyphs remain labeled with fitted view boxes and aspect ratios.
- All applicable popup controls retain their registry classes: dialog/bottom sheet, card, icon, button, avatar, input, search, checkbox, switch, slider, progress, badge, tab and selected indicator.
- Overlays and popups use `data-occluder="false"`. The system status bar is skipped with `data-annotation-skip="true"`.
- Modal/menu states skip the background scene. Cookie banners keep eligible background annotations. The scroll rail and simulated cursor remain eligible outside the scene wrapper.
- Tall popups scroll internally; their fixed header and close glyph remain reachable. Below-fold popup elements require internal scrolling before they can be exported as visible labels.

## Validation

`tests/validate.py` checks all states in both reference themes at seven viewport sizes, including document overflow, popup bounds, button rules, icon aspect ratios, ads, active fifth tab, pointer, and scroll rail presence.

`tests/extractor_check.py` checks representative exports through the existing shared extractor and verifies actual scroll percentages at five positions on mobile and desktop. Provide your shared package on PYTHONPATH.

```bash
python tests/validate.py --browser /path/to/chromium
PYTHONPATH=/path/to/project python tests/extractor_check.py --browser /path/to/chromium
```

The included JSON reports record actual results. Tests use a deterministic macOS-style system-bar fixture and Chromium; they do not assert pixel identity with real Coursera or exhaustive correctness of every bounding box. No inspection screenshots are packaged.

Workflow references: [Coursera Learner Help Center](https://www.coursera.support/s/learner-help-center?language=en_US), [Taking assignments](https://www.coursera.support/s/article/learner-000001563?language=en_US), [Course certificates](https://www.coursera.support/s/article/learner-000001268?language=en_US).
