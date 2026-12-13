# Research: Android Phone and Messages

Research completed before implementation on November 24, 2026. Reference apps: Phone by Google and Google Messages. This is an adaptive, screenshot-oriented interpretation of those apps, not a generic store or social-feed layout.

| Official source | Design/workflow evidence | Implemented screens |
| --- | --- | --- |
| https://play.google.com/store/apps/details?id=com.google.android.dialer | Calling, caller identification, spam warnings, visual voicemail and Call Screen | Phone Home, history, incoming/active call, voicemail |
| https://support.google.com/phoneapp/answer/3459196 | Caller-ID/spam controls, Home call entries, block/report actions | Spam rows, blocked list and confirmation sheets |
| https://support.google.com/phoneapp/answer/9118387 | Screening workflow, live transcript and availability limits | Call Screen transcript and call actions |
| https://support.google.com/phoneapp/answer/2811844 | Voicemail list, transcription/playback and carrier-dependent availability | Voicemail list, expanded player and settings |
| https://support.google.com/phoneapp/answer/2895524 | Calling, accessibility, sounds and quick-response settings | Phone settings and quick replies |
| https://play.google.com/store/apps/details?id=com.google.android.apps.messaging | Conversations, shared media, groups and RCS features | Inbox, conversation and group screens |
| https://support.google.com/messages/answer/13508703 | Differences between RCS, SMS and MMS | Channel-specific text/media, receipts and encryption indicators |
| https://support.google.com/messages/answer/7189714 | Connected/connecting/unsupported status, receipts and typing preferences | RCS settings states |
| https://support.google.com/messages/answer/6159880 | Attachments, voice messages and media sharing | Photo/media views, voice-note bubbles and attachment sheets |
| https://support.google.com/messages/answer/17499346 | Touch-and-hold reactions and message actions | Message selection, reaction/action sheet |
| https://support.google.com/messages/answer/9061432 | Spam reporting, blocking and the Spam & blocked folder | Spam folder and report/unblock sheets |
| https://support.google.com/messages/answer/7513219 | Business cards, promotional messages, quick actions and unsubscribing; business chats are not E2EE | Business thread with multiple promotional cards and unsubscribe states |

## Deliberate scope choices

- Default profile: Android, Google/Pixel-like Phone and Messages. Call Screen and visual voicemail are conditional device/carrier/region examples, not promises of universal Android availability.
- Phone navigation uses Home, Keypad and Voicemail. Favorites appear within Home. Contact lookup/details are represented as related calling flows; the pack is not a separate full Google Contacts replica.
- Wide viewports use a synthetic adaptive two-pane layout to preserve usable density. They are not claimed to be shipping desktop versions of the Android Phone app.
- The user's advertising request is modeled through fictional business promotional messages, not added banner-ad regions in the dialer or personal conversations.
- Dense call history, contacts, inboxes, transcripts and media have long vertical scroll. Incoming/active-call screens keep appropriate sparse controls instead of unrelated content.

## Synthetic data and imagery

Faker generates names, emails, company names and scenario text. Numbers use the reserved US fictional 555-0100–0171 range. No real contacts, calls, messages or account data are read. The message and call content is fictional.

Six stock photos are bundled for example chat attachments and offer artwork; original asset URLs are in `assets/media_sources.json`. They are visual examples, not proof of real conversations or endorsements. The Material Symbols font is bundled for compact icons; symbols approximate the reference UI rather than claiming to be proprietary platform glyphs.

RCS personal-chat scenes assume both participants use Google Messages and the applicable encryption features. SMS/MMS scenes omit RCS read-receipt and encryption indicators. Business chats omit the E2EE lock. No messages, calls, subscriptions or spam reports are sent.
