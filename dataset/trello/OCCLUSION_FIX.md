# Cookie banner / toast annotations
Replace templates/popup.html, templates/shell.html and renderers/runner.py.
Add renderers/annotation_renderer.py and renderers/occlusion.py.

The banner's actual section is the occluder; its transparent full-screen wrapper
is not. Background remains eligible for annotation in cookie_banner states.
A Trello-only isolated shared-renderer instance subtracts occluder rectangles
for cookie banner and visible-toast jobs. It does not change the shared module
or common file, or other states.

One rectangle is exported per element: the largest remaining fragment.
Other disconnected visible portions are omitted; the existing minimum visible
ratio threshold can discard heavily covered elements. Full-page extraction is
unchanged; this fix targets viewport annotations.

Verification: six geometry tests and all state/theme template renders.
No end-to-end screenshot/export verification in this environment.
