# Localization and logging setup

These are the steps for a new app. Follow the [localization and logging rules](../../rivia-apps/references/localization-and-logging.md) for the strings, events and screens you add.

Check this guidance and its examples against the fetched CoreUtils revision and installed tools before editing the app. If any information is outdated, stop and report it. No reference app repository is required.

## Localization setup

- Ask for the development language and supported locale codes when not supplied. Confirm that the fetched CoreUtils language picker supports those codes; do not invent a display name or silently substitute a locale.
- Confirm that importing `Localize_Swift` builds through CoreUtils' own dependency.
- Configure Xcode's development region and known regions to match the agreed languages. Create `<locale>.lproj/Localizable.strings` under the app's resource root and include them in the app target's resources. Verify target membership or the corresponding synchronized-group inclusion. Do not assume files on disk are automatically bundled. In a `.xcproj`, the top-level `"localizations": { "development": ..., "supported": [...] }` holds the development and known regions. Files under a `"kind": "folder"` entry belong to the targets in its `target-membership`, except paths listed in its `membership-exceptions`.
- Use the `.strings` extraction and synchronization workflow below. If a populated string catalog already owns the same table, resolve that format choice with the user before changing it; do not create competing `Localizable` tables.
- Keep `SWIFT_EMIT_LOC_STRINGS = YES` in all app configurations. The compiler setting does not replace extraction of the custom `.localized()` calls.

## Extract and synchronize resources

Run steps 1 to 5 of [localization-strings-sync](../../localization-strings-sync/SKILL.md), with these differences:

- Use the agreed base locale wherever that skill says `en`. `en` is an example, not an implicit fallback.
- Scan only app sources, excluding fetched package checkouts, build products, and test-only copy.
- Translate only the selected locales, preserving format specifiers, and verify that the built app contains the locale resources.
- Skip its commit step. Keep package-owned translations in the package and leave shared tooling unchanged.

## Logging setup

Read the `LogEvent`, `LogScreen`, and `Logger` declarations in the fetched CoreUtils checkout. Create `Logging/LogEvent+<App>.swift` and `Logging/LogScreen+<App>.swift` with the events and screens that actual app flows use.

The bundled root and Settings route use these definitions:

```swift
import CoreUtils

extension LogEvent {
    static let settingsOpened: Self = .init(name: "settings_opened", level: .info, category: .productAnalytics)
}
```

```swift
import CoreUtils

extension LogScreen {
    static let content: Self = .init(name: "content", level: .info, category: .productAnalytics)
    static let settings: Self = .init(name: "settings", level: .info, category: .productAnalytics)
}
```

The [integration examples](coreutils-examples.md) put `.logScreen(_:to:)` on the root and Settings screens and log `.settingsOpened` in the Settings action. Use domain-specific names for actual app screens when replacing the root content example. Leave preview suppression, persistence, service linking, retry behavior, and diagnostics in the shared implementation.

Verify the app's required bundle metadata and any startup configuration demanded by the fetched library. Keep required values required. In the running app, confirm the Settings event and screen reach the existing logger and that a logging runtime failure does not block the UI. Do not weaken the logger's explicit local-StoreKit or backend-verification failures to make setup appear successful.
