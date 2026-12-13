# Research and implementation map

Researched before building on November 21, 2026. Sources are official Apple pages. The simulator combines mobile App Store workflows with the responsive navigation of Apple's web catalog; it does not claim a pixel-perfect copy of every OS version.

| Official reference | Observed structure | Implementation |
| --- | --- | --- |
| https://apps.apple.com/us/iphone/today | Editorial artwork, App/Game of the Day, curated collections and event coverage | Today cards, editorial articles and event pages |
| https://apps.apple.com/us/iphone/games | Game discovery through curated collections | Games browsing and charts |
| https://apps.apple.com/us/app/duolingo-learn-languages/id570060128 | Identity, previews, ratings, reviews, events and app information | Product detail, screenshots, reviews and privacy pages |
| https://developer.apple.com/app-store/product-page/ | Product-page content and presentation guidance | Metadata, version notes and screenshot gallery |
| https://support.apple.com/en-asia/guide/iphone/iphc90580097/27/ios/27 | Main tabs, app details, downloads and authentication | Navigation, GET/OPEN/download ring states and purchase sheets |
| https://support.apple.com/en-us/102417 | Your Apps, device-specific purchases and redownloads | Purchased list and cloud download controls |
| https://support.apple.com/en-us/118212 | Searchable purchase history and filters | Account purchase history |
| https://support.apple.com/guide/iphone/see-your-purchases-and-subscriptions-iph4e3e7324f/27/ios/27 | Purchase and subscription management workflows | Subscription plans, renewal and cancellation scenarios |
| https://ads.apple.com/app-store/help/ad-placements/0081-ad-placement-options | Today, Search, search-result and product-recommendation ad locations | Labeled advertisements restricted to those page families |

Arcade is represented as a subscription collection without advertisements or in-app purchase labels. The simulated offer prices are illustrative.

## Artwork and data provenance

The bundled catalog uses Apple's public lookup endpoint to resolve actual app identities, icons and screenshots. `assets/catalog.json` records the listing and asset URLs; `assets/editorial.json` records the Today artwork URLs. This research download is already bundled, so capture does not fetch external artwork.

Names/artwork/developer identity are source references. Ratings, counts, pricing, version notes, privacy examples, event stories, account data and reviews are synthetic scenarios. Faker generates usernames, dates, accounts, order identifiers and prose; no source user review is copied. Editorial art is reused as visual reference under newly generated story captions, not as a claim about the actual event shown in that art. App artwork belongs to its respective owners.

Account settings and transaction sheets are illustrative UI states. Nothing signs in, purchases, downloads, or submits reviews to Apple.
