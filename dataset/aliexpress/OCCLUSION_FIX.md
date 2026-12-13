# Cookie banner and toast overlap fix
Replace templates/popup.html and renderers/runner.py.
Add renderers/annotation_renderer.py and renderers/occlusion.py.

Only the actual cookie banner section is an occluder; the transparent overlay is
not. The existing scene wrapper keeps background annotations eligible in banner
states. Toast occluder markup is retained.

The runner uses an AliExpress-only isolated instance of the installed shared
renderer for cookie banner and visible-toast jobs. Shared common source/module,
other states, and the existing review-scroll capture logic are unchanged.

One rectangle per element is exported: the largest uncovered fragment.
Other visible fragments are omitted. The existing minimum-visible-ratio check
still applies. This targets viewport annotations; full-page extraction is unchanged.

Verification: six geometry tests and 280 StrictUndefined template renders.
End-to-end browser screenshot/export verification remains pending.
Existing validation reports from the original ZIP are historical.
