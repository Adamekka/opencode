# Localization and logging

Follow the app's existing conventions and its docs where they are more specific.

## Localization

- Localize new user-facing strings, including accessibility labels and recoverable error messages. Keep developer-facing text, product IDs, URLs, resource identifiers and logging names unlocalized.
- Import `Localize_Swift` where needed. It resolves through CoreUtils, so never link its product, add a package reference or add another localization library.
- Localize complete sentences and labels. Add `Localizable.stringsdict` entries when copy names a counted thing, because one plural form doesn't fit every count or language.
- Let AppWrapper and its localization manager own runtime language changes, with the shared Settings language picker. Never add another language manager or refresh account state when the language changes.
- Localize onboarding pages and paywalls when they render. Keep their flow and configuration inside AppWrapper's closures so they follow language changes.

### Keep strings extractable

- Call `.localized(...)` on a quoted literal on the same line. Static extraction misses variables and computed keys.
- Use one complete format string for runtime values, such as `"literal %@".localizedFormat(value)`. Avoid interpolation and concatenated fragments.
- Localize-Swift uses the in-app language's plural rules and number format. `String(format:)` would use the device language.
- When editing Swift, leave keys in source for the [localization workflow](../../localization-strings-sync/SKILL.md). Never edit `Localizable.strings` manually.

For a long literal inside a call, place the directive **inside** the call immediately before the expression. This keeps `.localized()` on the literal's line.

```swift
Text(
    // swiftformat:disable:next wrap wrapArguments
    "Your subscription will renew at the end of the current billing period.".localized()
)
```

## Logging

App logs catch problems in production and show which features people use. Log every failure and unexpected state a user can reach, and every meaningful action and screen visit.

Read `docs/app-logging.md` in CoreUtils at the resolved revision before adding definitions.

- Use the app-lifetime account's `account.logger`. Never create another logger or add per-view startup, readiness checks, upload queues or logging adapters. Managers that only need logging receive this same `Logger` instead of the whole account.
- Add typed definitions to `Logging/LogEvent+<App>.swift` and `Logging/LogScreen+<App>.swift`. Use `static let` without runtime values and static factories with typed arguments for payloads. Callers never pass raw names or parameter dictionaries.
- Name them with stable, nonlocalized `snake_case` literals and an explicit severity and `LogCategory`. Use `productAnalytics` for user actions and screen visits, `lifecycle` for app and session transitions, and `diagnostics` for errors and technical operations.
- Put `.logScreen(_:to:)` on the outermost view of every screen, including each sheet, cover and pushed page, because it also measures the time spent there.
- Log actions in their handlers and completions only after the operation succeeds. Never repeat startup or purchase events that CoreUtils already logs.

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

### Failure events

- Give each failure event the underlying error, the failing phase or path, and non-identifying classifiers that distinguish causes without reproduction. Examples include URL scheme, HTTP status and content-type category.
- Pass the underlying error through the initializer's `error:` argument. Never send user content or identifiers, secrets, error descriptions or `userInfo`.
- Never alert or log errors for expected outcomes, including cancellation, user or organization restrictions, and deliberate app failures.
- Keep the app's recoverable error handling. Logging never replaces the message the customer sees.
