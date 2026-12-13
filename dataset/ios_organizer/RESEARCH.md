# Research: iOS Settings, Reminders, Notes and Find My

Research date: December 6, 2026. The request was interpreted as four iOS apps: Settings, Reminders, Notes and Find My. Primary references are Apple Support and the iPhone/iCloud User Guides. The package simulates documented interaction patterns, not an exact device/OS build.

| Primary reference | Applied pattern |
|---|---|
| [Find settings](https://support.apple.com/en-mide/guide/iphone/iph079e1fe9d/27/ios/27) | Search and grouped device settings for battery, activity, storage and privacy |
| [Screen Time schedules](https://support.apple.com/guide/iphone/set-schedules-with-screen-time-iphb0c7313c9/ios) | Downtime and app-limit scenarios |
| [Organize Reminders](https://support.apple.com/en-gb/119953) | Lists, ordering and subtasks |
| [Reminders sections and sorting](https://support.apple.com/guide/iphone/edit-and-organize-a-list-iph82596cb20/27/ios/27) | Sections, subtasks and sort choices; iCloud capability requirements vary |
| [Reminders Smart Lists](https://support.apple.com/en-my/guide/iphone/iphe882772ed/27/ios/27) | Today, Scheduled, Flagged and completed task collections |
| [Notes tags](https://support.apple.com/en-ie/guide/iphone/iphedddbfdf9/26/ios/26) | Cross-folder tag filtering and tag browser |
| [Notes Smart Folders](https://support.apple.com/en-ie/guide/iphone/iphc43adabc2/27/ios/27) | Filter-driven collections; conversion restrictions |
| [Lock Notes](https://support.apple.com/en-mo/guide/iphone/iphf177bb154/27/ios/27) | Locked-content gate and unsupported-content restrictions |
| [Locate devices and items](https://support.apple.com/en-us/104978) | Map selection, sound, approximate directions, Find Nearby, lost-device contact flow and no-location conditions |
| [Find My across devices](https://support.apple.com/guide/icloud/intro-to-find-my-mm11a95f979f/1.0/icloud/1.0) | Separate people, device and item collections |

Reminders is represented using different list structures instead of a single repeated card layout. Notes adds meaningful document/table/checklist and attachment regions, while lock states keep protected body content out of the rendered gate. Tag and attachment examples are not combined with lockable sample notes. Settings and Find My are visually distinct from note editors and task lists.

Find My maps are original diagrams of a fictional area. Marker coordinates are CSS positions, not latitude/longitude. Locations and nearby distances do not come from people or devices. Offline, no-location and lost-mode scenarios are deliberately separate. All Lost Mode/Erase controls are inert screenshot elements; no account service or hardware is contacted.

Activity numbers, exact list sizes, demo notes, device names, responsive layouts, barcode-free map art and optional promotional cards are dataset design choices. The promotions are explicitly synthetic, not a claim that Apple's native utility apps display third-party ads. Settings and Find My are kept ad-free. Four stock photos support Notes attachments; original sources are in assets/media_sources.json. Icons are original SVG strokes rather than redistributed SF Symbols artwork.
