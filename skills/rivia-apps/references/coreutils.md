# CoreUtils in apps

CoreUtils' docs own the details. Read the linked document at the app's resolved revision before changing one of these areas.

## Startup and account

See `docs/app-startup.md`.

- Keep one account for the lifetime of the SwiftUI `App`, shared by all its windows, and pass it to `AppWrapper`. Never construct an account in `body` or create a second one for Settings.
- Let CoreUtils own persisted purchase state and shared services. Leave shared account startup, logger linking, purchase refresh, saved appearance and language updates in `AppWrapper`.
- Preserve required startup diagnostics instead of inventing fallback values.
- Get `SettingsConfig` and the feedback runtime through `AppWrapper`'s environment.

## Onboarding and paywalls

See `docs/onboarding.md`, and [rivia-paywall](../../rivia-paywall/SKILL.md) for offers and paywall states.

- CoreUtils owns onboarding progress, Premium skipping, StoreKit loading, purchase, restore, and the Close and Restore toolbar items. The app owns the layout, fit, Dynamic Type, artwork, copy and accessibility of every page and paywall it designs.
- Never hide the navigation bar or toolbar on a paywall, because that hides Close and Restore. Tint them with `.paywallToolbarTint(_:)` when the design needs it.

## Theme colors

See `docs/settings.md`.

- For buttons, text and symbols in the theme color, use CoreUtils' accent styles from `docs/settings.md`, such as `.accentProminent` and `.accentText`. The system's own styles are unreadable on the yellow theme.

## Widgets, links and paywall triggers

See `docs/usage-data.md`.

- Pass every widget and web link that can open the app as `entryPoints`, or `[]` when it has none.
- Put `onOpenURL` and `onContinueUserActivity` handlers inside AppWrapper's content, not around it. Otherwise a link that launches the app counts as a direct opening.
- Give each paywall the app shows itself a `PaywallTrigger` for the feature or limit that leads to it.

## Notifications

See `docs/feedback.md` and `docs/notifications.md`.

- Subclass `FeedbackApplicationDelegate` when the app needs its own delegate, and preserve its callbacks by calling `super`.
- Never mark an overridden `userNotificationCenter` callback `nonisolated` or `@concurrent`. Only a delegate that `FeedbackApplicationDelegate` forwards to can be `nonisolated`.
- If the app sends its own notifications, create their delegate in `App.init`. CoreUtils forwards to the delegate it finds at launch, and one set later replaces the feedback delegate.
- Keep notification permission in the shared feedback flow.

## Backups

See `docs/archive-backups.md` and `docs/kvs-backup.md`.

- Let AppWrapper own registration and lifecycle of each backup manager. Settings derives availability from the registered managers.
- Hold an archive backup in the app's `@State`, not `@StateObject`, and follow it with `.onReceive(manager.$canOpen)`. Observing it at the root can rebuild an open sheet in the background and lose typed text.

## Privacy manifest

See `docs/privacy-manifest.md` and `docs/usage-data.md`.

- Keep a `PrivacyInfo.xcprivacy` in the app and in each extension that links CoreUtils. CoreUtils' own manifest doesn't cover them, because CoreUtils is linked statically.
- List the API reasons CoreUtils asks for and any the app's own code needs. Also list the data the app collects, including CoreUtils' usage, crash and performance data.
- When the collected data changes, report which App Store privacy answers and privacy policy sentences need an update.
