# Cookie banner / toast overlap fix

## Confirmed cause
The supplied all_common.py returns the original box for internal occlusion.
This preserves rectangles through floating banners and toasts. The failure
was reproduced by executing its actual clipping functions.

## Files to install
Replace templates/shell.html, templates/popup.html, renderers/runner.py.
Add renderers/annotation_renderer.py and renderers/occlusion.py.
Existing styles.css in this archive retains the earlier bottom-system-bar spacing fix.

The runner imports the Airbnb adapter. For cookie banner and visible toast jobs,
it loads an isolated instance of the installed common renderer and replaces only
that instance's clipping routine. The common source file and shared module are
unchanged. Other Airbnb states continue to use the original shared renderer.
Direct imports of all_common.render_page bypass this adapter.

## Annotation behavior
- Visible background stays eligible for annotation.
- Only the actual cookie banner and toast are occluders.
- The transparent overlay is not an occluder.
- The existing extractor excludes an occluder's own descendants from clipping.
- Rectangle subtraction retains the largest uncovered rectangle per element.
  Other disconnected visible portions are omitted because the export uses one
  rectangle per element. Existing minimum-visible-ratio checks still apply.
- This correction applies to viewport annotation extraction; full-page extraction
  has a separate path in the supplied common module and is unchanged.

## Verification
6 geometry tests passed, including internal, edge, full, disjoint and multiple
occluders, plus 64 cover positions. Original internal-cover failure reproduced.
Python sources parse. Earlier template revision passed 280 state/theme renders.
End-to-end screenshot/YOLO export remains unverified here; Chromium launch was
blocked and the common classes/viewport package is not bundled.
Run tests/extractor_check.py in your project for integration checks.
