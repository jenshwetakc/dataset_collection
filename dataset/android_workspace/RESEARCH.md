# Research: Android screen recording, Settings and Files

Research date: December 6, 2026. Primary references are Google Android/Pixel Help and Files by Google Help. UI details depend on device, OEM and Android release. These are synthetic adaptations, not screenshots or an exact build reproduction.

| Source | Pattern used |
|---|---|
| [Pixel screen recording](https://support.google.com/pixelphone/answer/14639773?hl=en) | Quick Settings entry, countdown, single-app or entire-screen recording, audio choices and notification-based stop |
| [Android screenshots/recording](https://support.google.com/android/answer/9075928?hl=en) | Audio and touch-display choices; device-dependent recording support |
| [Security and privacy settings](https://support.google.com/pixelphone/answer/2824802?hl=en) | Security status, updates, device unlock and privacy controls |
| [Pixel battery help](https://support.google.com/pixelphone/answer/6090612?hl=en) | Battery usage and charging-related settings inspire the battery screen |
| [Files overview](https://support.google.com/files/answer/9848742?hl=en) | Browse/search/rename, move/copy, cleanup suggestions and duplicate files |
| [Safe folder](https://support.google.com/files/answer/9935264?hl=en) | PIN-protected collection, move-in/out workflow; sharing/backup unavailable inside Safe folder |
| [Files Trash](https://support.google.com/files/answer/10607740?hl=en) | Trash, restore and retention patterns |

Implementation choices: the exact device information, network names, activity values, layouts, captured app miniatures and app metadata are fictional. Settings screens are inspired by common Pixel/Android patterns; no universal Android menu layout is claimed. The About page explicitly labels its device/build details as synthetic. Capture library and review are Files/media companion flows, since the native recorder is primarily System UI. Selfie recording and Ask-style advanced features are omitted because availability varies.

Safe files and Trash items are excluded from ordinary file listings/search/recording libraries. The locked Safe folder never displays protected thumbnails. Moving out is depicted separately and sharing is unavailable in that screen. All these are visual state filters, not cryptographic protection.

Optional repeated ads occur only in explicitly labeled synthetic file-manager variants. They are not represented as native Android Settings/recorder behavior or asserted Files by Google inventory. Faker supplies personal-looking content without using real account data. Four stock photos support image file previews; their original Unsplash URLs and subjects are recorded in assets/media_sources.json. The Material Symbols font license is bundled separately.
