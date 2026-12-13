# Research: iOS communication apps

Research date: December 6, 2026. Primary references are Apple's iPhone User Guide and Support pages. The pack models documented interaction patterns with synthetic data; it does not assert exact visual fidelity to a device/release. Features vary with OS, carrier, region, device, account and language.

| Source | Pattern applied |
|---|---|
| [Phone Unified and Classic layouts](https://support.apple.com/en-ie/126076) | Explicit layout choices; Unified combines favorites, chronological calls and voicemail, while Classic keeps separate tabs |
| [Phone settings](https://support.apple.com/en-gb/guide/iphone/iph6e5e72b79/ios) | Navigation/filter and calling settings vary with chosen layout |
| [Send/reply to messages](https://support.apple.com/en-ie/guide/iphone/iph82fb73ba3/27/ios/27) | Starting conversations, choosing recipients and replying to messages |
| [Contact information](https://support.apple.com/en-ie/guide/iphone/iph3e0ca2db/27/ios/27) | Contact cards and actions for calling, messaging, FaceTime and email |
| [My Card and Contact Poster](https://support.apple.com/en-ie/guide/iphone/iph18b749db1/ios) | Editable personal card, photo, poster and sharing choices |
| [FaceTime links](https://support.apple.com/en-ie/guide/iphone/iphfc9b58aaa/ios) | Shareable invitations and joining from supported browsers |
| [Group FaceTime](https://support.apple.com/en-tm/guide/iphone/iph405ab67de/ios) | Multi-person calling and adding participants |
| [Get started with FaceTime](https://support.apple.com/en-gb/guide/iphone/iphc4774d8d8/ios) | Calls, links and unavailable-recipient video-message flows |

Phone uses both Classic and Unified variants. The pack avoids implying carrier voicemail, transcripts or region-dependent message categories are universally available. Transaction/promotion filtering is an optional scenario inspired by filtering configurations, not a universal default inbox. AI-only summaries/translations and poll-generation features are intentionally omitted. Native iPhone use on tablet/desktop-sized viewports is a synthetic adaptation for dataset coverage.

Messages receives fictional promotions as clearly labeled business content. This is not evidence that Apple places native banner ads across its communication apps. Phone call screens, Contacts and FaceTime are ad-free. Generic brands, business messages, counts and contact metadata are dataset choices. No .test link connects to a real FaceTime session.

Photos come from Unsplash image endpoints; original URLs are recorded in assets/media_sources.json. Stock portraits illustrate fictional participants and do not identify actual callers. The same small set repeats; this is documented rather than presented as a large unique media corpus. UI icons are original simple SVG stroke drawings in generators/icons.py, not redistributed SF Symbols assets.
