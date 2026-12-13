# Android utility research

Researched December 6, 2026 from primary Google documentation. This pack combines Android patterns into synthetic, state-driven screens. It does not claim pixel-for-pixel parity with a specific release or device.

| App | Reference | Pattern used |
|---|---|---|
| Clock | https://support.google.com/clock/answer/2840926?hl=en | Alarm creation, digital/analog time choice, repeat, toggles, snooze, sound and deletion |
| Clock | https://play.google.com/store/apps/details?id=com.google.android.deskclock | Alarm, world clock, timers, stopwatch and bedtime capabilities |
| Bedtime | https://support.google.com/pixelphone/answer/9887159?hl=en | Bedtime/wake schedule, sunrise alarm, sleep sounds, activity and upcoming events; some features require Digital Wellbeing/permission |
| Calendar | https://support.google.com/calendar/answer/6110849?co=GENIE.Platform%3DAndroid&hl=en | Schedule, day/week/month navigation, jump to today |
| Calendar tasks | https://support.google.com/calendar/answer/9901136?co=GENIE.Platform%3DAndroid&hl=en | Tasks on Calendar and pending-task workflows |
| Calendar settings | https://support.google.com/calendar/answer/6084644?co=GENIE.Platform%3DAndroid&hl=en | Duration, notification and calendar settings |
| Calculator | https://support.google.com/pixelphone/answer/18872014?hl=en | Basic, scientific, units; trigonometry/logarithms; measurement categories |

Implementation decisions: dense agendas, list lengths, exact sample events, wide-screen layouts, advertising, precision preferences and notification copy are synthetic dataset choices. Stock Google utility apps are not represented as ad-supported. Ads are explicitly marked and configurable. The current Calculator reference includes newer device-specific capabilities; Ask Math is deliberately omitted to avoid implying generic Android availability. No network-dependent currency rate state is fabricated. Scientific examples use degrees unless the RAD state is selected.

The local Material Symbols font is reused from the supplied project pack; Apache 2.0 licensing metadata accompanies it. No external images are needed for these utility interfaces. The analog clock and bedtime activity bars are built from CSS so they do not introduce stock photography into native utility views.
