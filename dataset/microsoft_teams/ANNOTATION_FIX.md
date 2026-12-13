# Teams cookie and pointer annotation correction

## Install
Replace templates/base.html and renderers/runner.py.
Add renderers/annotation_renderer.py and renderers/occlusion.py.
Use the updated runner: imports directly from common.all_common bypass this fix.

## Cookie / notification overlap
The existing surfaces.html already marks non-modal surfaces as occluders.
An isolated instance of the installed shared renderer now subtracts covered
rectangles for popup_mode cookie and notification. The largest uncovered fragment
is retained per element; other disconnected fragments are omitted. Existing
minimum-visible-ratio thresholds still apply. Background remains enabled in
these states. Modal behavior is unchanged.

## Pointer
The pointer remains attached to document.body so popup transforms and scrolling
containers cannot change its fixed coordinate system. The local extractor
excludes popup rectangle clipping for mouse_pointer only, after the shared
actual-visibility check. CSS hit testing remains enabled. Popup internal scroll
events refresh its target placement. This does not bypass hidden/offscreen or
annotation-skip checks.

## Scope and validation
No shared source file or shared imported module is changed.
Viewport extraction only; full-page extraction is unchanged.
280 StrictUndefined renders (all states at 320 and 3440px widths) passed.
Six geometry tests passed; all Python and Jinja source syntax checks passed.
Browser-based screenshot/export verification remains pending. The included
original validation reports do not certify this revision.
