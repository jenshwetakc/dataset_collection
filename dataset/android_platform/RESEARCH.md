# Android reference research

Research date: December 6, 2026. Primary sources were Android Help, Pixel Help, AOSP source documentation and Android API documentation. Android versions, OEMs, policy and device form factors differ; the pack uses recognizable patterns rather than claiming an exact current device build.

| Primary source | Findings applied |
|---|---|
| [Android Quick Settings](https://support.google.com/android/answer/9083864?hl=en) | First swipe shows initial settings; a second expands the panel. Tiles can be enabled, moved/added, and used to adjust settings. Media has its own controls. |
| [AOSP QS tiles documentation](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/packages/SystemUI/docs/qs-tiles.md) | Distinct compact/expanded Quick Settings and stateful tile presentation inform tile and editor screens. |
| [Find/delete Android files](https://support.google.com/android/answer/9110661?hl=en) | File categories, sort by name/date/size, opening, sharing and Trash flows. Device file-manager presentation may vary. |
| [Pixel app installation sources](https://support.google.com/pixelphone/answer/7391672?hl=en) | Installing from other sources can require a source-specific allowance. Unknown apps carry security risks; Play Protect can warn or block. |
| [PackageInstaller API](https://developer.android.com/reference/android/content/pm/PackageInstaller) | Installation can require user action, succeed, or fail for storage, invalid package, compatibility, conflict or policy reasons. These become distinct result states. |
| [PackageInstaller session parameters](https://developer.android.com/reference/android/content/pm/PackageInstaller.SessionParams) | Required user action may lead to STATUS_PENDING_USER_ACTION. Permission requirements and policy depend on platform/API context. |

The exact lockscreen appearance, power grid, recents miniatures, volume panel spacing, sharing suggestions, permission wording and installer metadata in this pack are synthetic visual adaptations, not screenshots extracted from these sources. Modern runtime permissions are modeled separately from install confirmation; no outdated all-permissions-at-install list is presented. Package-details capabilities are sample metadata, not evidence of actual APK inspection.

Installation failure states model the documented reason categories without presenting developer API codes as normal user-facing text. Verification outcomes are only illustrative. The mockup does not declare a real package safe, advise bypassing security checks or execute any installation. New verification policy wording varies by Android version, account, region and device.

Advertisements are deliberately excluded from native System UI and security/installer prompts. Optional repeated fictional ads are confined to explicitly marked download-manager augmentation variants. File counts, synthetic notifications, fictional brands, exact metadata and responsive desktop layouts are dataset design choices. Long file and notification content is generated with seeded Faker. The bundled Material Symbols font comes from Google's font distribution; the accompanying license is in assets/FONT_LICENSE.txt.
