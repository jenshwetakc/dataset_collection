# Android Camera & Gallery dataset pack

22 Jinja page entry templates, 139 named states, reusable layouts/macros, seeded Faker generators, bundled imagery and icon font. Inspired by Pixel Camera and Google Photos on Android; synthetic scenes, not an exact device build. No preview or common renderer is included.

## Install and render

Place this folder at `social_media/android_camera_gallery` in your existing Python project. Install requirements.txt, then install the Playwright Chromium browser on your rendering host. From the project parent:

```bash
python -m pip install -r social_media/android_camera_gallery/requirements.txt
python -m playwright install chromium
python -m social_media.android_camera_gallery --apps camera gallery --samples 1 --viewports standard_android
python -m social_media.android_camera_gallery --pages gallery_editor --states crop brightness markup --samples 2 --viewports small_mobile tablet_portrait
```

`config.py` centralizes sample count, pages, states, selected viewports, worker count, scroll positions, output, themes and asset override. Every configured state renders for each sample. Default concurrency is four; media is bounded per sample/page. `page_states.json` is the complete screen/state index.

The runner imports `render_page` from `social_media.common.all_common`. Change `COMMON_RENDERER_MODULE` to the actual module in your repository if different. The call follows the supplied renderer example: `context_key='app_data'`, page_data/system/theme/viewport, template/output paths, annotation profiles, capture flags and scroll percentages. Since the actual common renderer, palette generator and annotation class registry were not attached, validate those interfaces in your repository. The theme uses the supplied `generate_accessible_theme(mode=...)` API. Remove the unused BRAND_SEED option if you do not extend that API.

## Screen coverage

Camera: Photo, Video, Portrait, Night Sight, Panorama, settings and capture review. Gallery: Photos timeline, Collections, albums, viewer, editor, search, memories, sharing, Archive, Trash, Locked Folder, backup, storage, print store and creation tools. States include selection, focus, recording/paused, timer, zoom, editing adjustments, crop handles, backup progress, permission dialogs, deletion, account/notifications, sharing and plan selection.

This is a screenshot dataset pack. Controls depict states; they do not operate a device camera, authenticate, upload photos, record video, make purchases or change a live account. Video states show a still frame. Wide layouts are deliberate synthetic adaptations for the viewport matrix. Local stock photos repeat across a large generated library; override `ASSETS_DIR` or use `--assets-dir` with your own licensed images for greater visual diversity. Names, captions, locations, emails and album titles use seeded Faker. UI terminology stays meaningful and fixed. The front-camera state uses an alternate mirrored stock scene, not a selfie model. Document search shows an honest empty result because no document assets are bundled.

## Annotation contract

- Text buttons: tight `.button-content` bounds.
- Icon + text: combined `.button-content` button bounds; separate glyph icon.
- Filled/outlined buttons: entire visible button bounds; separate glyph icon.
- Icon-only buttons: `annotate="false"`, `data-annotate="false"`, no button class; separate 22px glyph box (16px in system status).
- Shutter is an actual visible circular button, annotated over its full silhouette.
- Modal opening marks the application ancestor `data-annotation-skip="true"`. The active sheet is outside that ancestor. Your extractor must honor ancestor suppression. Dialog/card + child classes are intentional across component/element profiles; do not combine profiles if you want mutually exclusive boxes.
- `data-class` provides class labels. `data-semantic` supplies readable seeds. scene.js makes runtime semantic IDs unique with page, state and occurrence index. `window.androidCameraGalleryDebug()` returns bounds and ancestor skip status.
- Images, icons, checkbox/switch/radio inputs, sliders, progress, navigation and selection handles have dedicated classes. Map these to your existing class registry as needed. Date headings and static prose are not falsely marked as buttons.
- Page scrollbar is a position indicator derived from actual window scroll; the common renderer scrolls the document at configured percentages. It is hidden for fixed viewfinders/editors/viewers and when a modal opens. Sheet content uses its own native scrollbar; scroll `.sheet-body` in your renderer for extra deep-modal captures.

Print products and storage offers appear only in relevant gallery screens, with synthetic prices. No third-party banner inventory is invented inside Pixel Camera. See RESEARCH.md and assets/media_sources.json.

## Validation

```bash
python -m pip install -r requirements-dev.txt
python tests/validate.py
```

StrictUndefined rendering passes for all 139 states. Seed reproducibility, icon-only structure, modal suppression, timeline/search privacy filters, image decoding and Python syntax pass. Browser launch failed on this host. Geometry, contrast in generated themes, hit testing, occlusion and final screenshot quality require your normal Playwright renderer; they are not certified by static checks. No screenshots or previews were created.
