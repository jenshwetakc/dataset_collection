# Research and implementation map

Researched December 6, 2026. Apple iPhone User Guide pages and support articles are the primary references. Public guide pages are version-dependent; this package models familiar iOS utility workflows rather than claiming pixel-identical reproduction of a particular release. No shared generic dashboard is used across these apps.

| App | Apple source | Supported design cues | Package interpretation |
|---|---|---|---|
| Measure | https://support.apple.com/guide/iphone/measure-dimensions-iphd8ac2cfea/ios | Camera scan, add points, automatic rectangle, approximate dimensions, ruler view, captured measurement | Dark viewfinder with geometric overlays, explicit unit/capture states |
| Measure / Level | https://support.apple.com/en-euro/guide/iphone/iphbd435673d/ios | Tilt angle and level state | Large angle display, alignment background, reference state |
| Magnifier | https://support.apple.com/guide/iphone/magnify-information-iphe867dc99c/ios | Zoom slider, freeze frame, activity sets, controls and detection on supported devices | Separate live/frozen/detection/activities/control/reader layouts; simulated scene detection |
| Notes | https://support.apple.com/en-au/102288 | Tags, tag browser and filtering, Smart Folders, restrictions on tagged locked notes | Tags, long notes lists, checklists, tables, attachments, scanning and activity surfaces; no tagged locked-note scenario |
| Files | https://support.apple.com/en-kg/guide/iphone/iphc61044c11/ios | Browse locations, list/icon views, sort options, folder actions, scanning, server connection, delete | Dense lists/grids, actions sheets, downloads, preview, shared/deleted collections |

The six states per page vary the document or collection, camera overlays, selected elements, view mode, controls, progress, filters, notifications or modal content. All textual records are fictional; photos serve as illustrative attachments and viewfinder backgrounds.

## Deliberate dataset extensions

The Measure history page is a synthetic review collection, not an asserted native tab. Advertisement cards are optional, labeled synthetic augmentation in Notes/Files rather than native advertising. An always-visible scroll track and numeric scroll percentage are capture/debug features. Wide-screen expansion is responsive dataset coverage, not a claim that all these iPhone apps ship a desktop interface. Camera targeting boxes do not establish real measurement/detection accuracy. Shared documents and notification banners are simulated, not synced accounts.
