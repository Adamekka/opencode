# Localization and logging

Check this guidance and its examples against the fetched CoreUtils revision and installed tools before editing the app. If any information is outdated, stop and report it. No reference app repository is required.

## Localization setup

- Ask for the development language and supported locale codes when not supplied. Confirm that the fetched CoreUtils language picker supports those codes; do not invent a display name or silently substitute a locale.
- Use `Localize_Swift` with the existing CoreUtils integration. CoreUtils does not re-export `Localize_Swift`; existing apps import it through the transitively resolved `localize-swift` package without linking that product or adding a separate package reference. Keep that setup and confirm the import builds. Do not add a second localization library.
- Configure Xcode's development region and known regions to match the agreed languages. Create `<locale>.lproj/Localizable.strings` under the app's resource root and include them in the app target's resources. Verify target membership or the corresponding synchronized-group inclusion. Do not assume files on disk are automatically bundled. In a `.xcproj`, the top-level `"localizations": { "development": ..., "supported": [...] }` holds the development and known regions. Files under a `"kind": "folder"` entry belong to the targets in its `target-membership`, except paths listed in its `membership-exceptions`.
- Use the `.strings` extraction and synchronization workflow below. If a populated string catalog already owns the same table, resolve that format choice with the user before changing it; do not create competing `Localizable` tables.
- Keep `SWIFT_EMIT_LOC_STRINGS = YES` in all app configurations. The compiler setting does not replace extraction of the custom `.localized()` calls.
- Let AppWrapper and its localization manager own runtime language changes. Use the shared Settings language picker. Onboarding pages and the paywall design localize their own copy with `.localized()` when they render, and the flow and paywall configuration stay inside AppWrapper's closures. Do not add another language manager or refresh account state when the language changes.

## Localized source

Follow the [swift](../../swift/SKILL.md) skill's rules for `.localized()`, `.localizedFormat(...)`, and the swiftformat wrap directive. Import `Localize_Swift` where needed. Localize complete sentences and labels, including accessibility labels and recoverable error messages. Keep product IDs, URLs, resource identifiers, and logging names unlocalized. Add `Localizable.stringsdict` entries when copy names a counted thing, because one plural form doesn't fit every count or language.

## Extract and synchronize resources

Run steps 1 to 5 of [localization-strings-sync](../../localization-strings-sync/SKILL.md), with these differences:

- Use the agreed base locale wherever that skill says `en`. `en` is an example, not an implicit fallback.
- Scan only app sources, excluding fetched package checkouts, build products, and test-only copy.
- Translate only the selected locales, preserving format specifiers, and verify that the built app contains the locale resources.
- Skip its commit step. Keep package-owned translations in the package and leave shared tooling unchanged.

## Logging setup

App logs serve two purposes: catching problems and bugs in production, and analyzing which features users use. Log every failure and unexpected state a user can reach, and every meaningful user action and screen visit, so that both questions can be answered from the logs.

Read `docs/app-logging.md` and the `LogEvent`, `LogScreen`, and `Logger` declarations in the fetched CoreUtils checkout. AppWrapper starts and links the logger held by the app-lifetime Account. Use `account.logger`; do not create another logger or add per-view startup, readiness checks, upload queues, or logging adapters.

Create app-owned `Logging/LogEvent+<App>.swift` and `Logging/LogScreen+<App>.swift` files. Define events and screens used by actual app flows. Use `static let` for definitions without runtime values and static factories with typed arguments for payloads. Each definition owns its name, severity, category, and parameter encoding. Callers pass complete typed definitions instead of raw names or parameter dictionaries.

Logging names are stable, nonlocalized `snake_case` string literals with an explicit severity and `LogCategory`. Use `productAnalytics` for user actions and screen visits, `lifecycle` for app and session transitions, and `diagnostics` for errors and technical operations. Match the fetched API's name limits. Do not put user-authored text, secrets, error descriptions, or `userInfo` in remote payloads. Use the initializer's `error:` argument for the underlying failure; CoreUtils owns error identifiers and debug diagnostics.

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

For app-specific operations, this separate example shows typed payload and error factories. Add only the definitions needed by real callers, using the actual operation's names and domain values.

```swift
import CoreUtils

extension LogEvent {
    static func itemsLoaded(count: Int) -> Self {
        .init(name: "items_loaded", level: .info, category: .productAnalytics, parameters: ["item_count": .integer(Int64(count))])
    }

    static func itemsLoadFailed(error: any Error) -> Self {
        .init(name: "items_load_failed", level: .error, category: .diagnostics, error: error)
    }
}
```

In views, read the existing account with `@Environment(Account.self)`. Put `.logScreen(_:to:)` on the outermost view of every screen, including each sheet, cover and pushed page, because it also measures the time spent there. Log action events in their handlers and completion events only after successful operations. In catch blocks, pass the underlying error to the typed factory while preserving the app's recoverable error handling. Managers that need only logging receive this same Logger rather than the entire account. Honor Logger's actor isolation.

The [integration examples](coreutils-examples.md) put `.logScreen(_:to:)` on the root and Settings screens and log `.settingsOpened` in the Settings action. Use domain-specific names for actual app screens when replacing the root content example. Avoid duplicate tracking of shared startup or purchase events already owned by CoreUtils. Leave preview suppression, persistence, service linking, retry behavior, and diagnostics in the shared implementation.

Verify the app's required bundle metadata and any startup configuration demanded by the fetched library. Keep required values required. In the running app, confirm the Settings event and screen reach the existing logger and that a logging runtime failure does not block the UI. Do not weaken the logger's explicit local-StoreKit or backend-verification failures to make setup appear successful.
