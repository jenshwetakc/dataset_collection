# Real-world references

Research date: December 6, 2026. Primary sources: Google Help documentation. Features vary by Pixel model, Android release, Photos rollout, account and region. This package combines researched interaction patterns into synthetic dataset screens rather than claiming an exact screenshot of a particular build.

| Reference | Observed pattern | Pack application |
|---|---|---|
| [Pixel Camera settings](https://support.google.com/pixelcamera/answer/2838995?hl=en) | Flash, timer, composition and advanced photo controls | Photo settings sheet, grid, camera preferences |
| [Record video on Pixel](https://support.google.com/pixelcamera/answer/7064897?hl=en) | Video capture, pause and stabilization; device-dependent options | Recording/paused views, resolution and stabilization states |
| [Edit photos on Android](https://support.google.com/photos/answer/6128850?co=GENIE.Platform%3DAndroid&hl=en) | Crop, adjustment, filters and markup; save behavior varies | Separate editor controls, crop handles, save-copy dialog |
| [Locked Folder](https://support.google.com/photos/answer/10694388?co=GENIE.Platform%3DAndroid&hl=en) | Screen lock, excluded from normal photos/search/albums; restricted actions | Locked gate, unlock state, protected-photo filtering, move-out controls |
| [Archive](https://support.google.com/photos/answer/7362432?co=GENIE.Platform%3DAndroid&hl=en) | Archived items hidden in main timeline but retained in search/albums | Separate archive collection and timeline filter |
| [Manage storage](https://support.google.com/photos/answer/9284827?co=GENIE.Platform%3DAndroid&hl=en) | Storage review and upgrade paths | Cleanup categories, quota and plan states |
| [Order prints](https://support.google.com/photos/answer/9380189?co=GENIE.Platform%3DAndroid&hl=en) | Regional print-product purchasing | Simulated product offers/order sheet, no purchase |
| [Photo books](https://support.google.com/photos/answer/7378942?co=GENIE.Platform%3DAndroid&hl=en) | Photo book product workflow | Synthetic book product selection |
| [Create in Photos](https://support.google.com/photos/answer/6128862?co=GENIE.Platform%3DAndroid&hl=en) | Creation tools and Create navigation | Collage, highlight video and animation state illustrations |

Dense content, exact counts, layouts on desktop, generated prices, notification copy and repeated stock-library records are dataset design choices. Camera capture never includes promotional banners. Multiple gallery promotions depict first-party print/storage offers. Device-protected Locked Folder is only visually simulated; these HTML templates provide no security boundary.

Bundled stock imagery is fetched from Unsplash image URLs; exact original URLs and attribution/source metadata are recorded in assets/media_sources.json. Use your own licensed collection if your redistribution policy requires a different asset source. The local Material Symbols font comes from Google's fonts distribution; see FONT_LICENSE.txt.
