---
name: swift
description: When Swift or RiviaCorp apps.
---

# Swift preferences

Use Swift 6 or newer language mode for every target and Swift tool.

## Tooling by task

| When | Action |
| --- | --- |
| Read-only review or question | Skip tooling sync. It upgrades tools and rewrites config files. |
| Before the first Swift edit | From inside the repository, run `<skill-dir>/scripts/sync-tooling.sh` using this skill's directory for `<skill-dir>`. |
| Only after all Swift edits are complete | Run `swiftformat .` from the repository root. SwiftFormat can delete unused private code, including code you haven't connected to its callers yet. |
| Task completion checkpoint after Swift edits | Run `swiftlint` from the repository root. Run it earlier only on request. |

The script upgrades SwiftFormat and SwiftLint via Homebrew and regenerates configuration from [Adamekka/config-files](https://github.com/Adamekka/config-files/tree/main/swift).

| Generated file | Put project settings here | Example |
| --- | --- | --- |
| `.swiftformat` | `.swiftformat.local` | `--exclude Vendor` |
| `.swiftlint.yml` | `.swiftlint.local.yml` | `excluded:` |

Never edit generated files directly. Move any settings lost during regeneration into the corresponding local file. Rerun the script after editing local settings.

## Types and files

- Organize files by feature. Create `Views`, `ViewModels`, `Managers`, and `Models` folders only when they have files to group.
- Give each top-level type its own file. Nest a type used by only one parent inside that parent.
- Prefer `struct` for utilities and values unless identity, inheritance, or reference semantics are required.
- Group code with `MARK` sections in the type's main file. Avoid scattered extensions and `Type+Feature.swift` files unless visibility or another strong reason justifies the split.
- In `@Observable` classes, use `@ObservableUserDefault` for `UserDefaults`-backed properties.

| Enum task | Rule |
| --- | --- |
| Iterate over every case | Use `CaseIterable` and `allCases`. Never hardcode a case array. |
| Select behavior or values for every case | Use an exhaustive `switch` without `default`. Avoid ternaries that silently route future cases into an existing branch. |

## Localization and logging

When extending app features, follow the project's existing localization and logging conventions.

- In localized apps, localize new user-facing strings. Developer-facing text needs no localization.
- In apps with logging, log failures and unexpected states for production diagnosis. Log meaningful actions and screen visits to measure feature usage.

### Failures that reach the user

- In apps using CoreUtils logging, AppPlatform alerts the user when an app logs an `error` event name for the first time, or when far more sessions than usual log an `error` or `warning`. Give each cause that needs attention its own `error` event name. A new cause logged under an existing name alerts nobody until it spikes.
- In backends, `logger.error` and `logger.critical` alert nobody. Send failures that need the user through BackendUtils' Discord webhook.
- `assertionFailure` does nothing in Release. Log an `error` event or send an alert beside it.
- Use `try?` only when every error it can hide is an expected outcome. Otherwise catch the error and report it.

### Keep strings extractable

- Call `.localized(...)` on a quoted literal on the same line. Static extraction misses variables and computed keys.
- Use one complete format string for runtime values, such as `"literal %@".localizedFormat(value)`. Avoid interpolation and concatenated fragments.
- Localize-Swift uses the in-app language's plural rules and number format. `String(format:)` would use the device language.
- When editing Swift, leave keys in source for the localization workflow. Never edit `Localizable.strings` manually.

For a long literal inside a call, place the directive **inside** the call immediately before the expression. This keeps `.localized()` on the literal's line.

```swift
Text(
    // swiftformat:disable:next wrap wrapArguments
    "Your subscription will renew at the end of the current billing period.".localized()
)
```

## CoreUtils and project docs

- When importing `CoreUtils`, inspect the referenced implementation in `../CoreUtils` at the app's resolved revision. Use `git -C ../CoreUtils show <revision>:<path>` because the checkout's HEAD can differ.
- For CloudKit, use CoreUtils helpers and follow its CloudKit docs.
- Keep async `UNUserNotificationCenterDelegate` callbacks on the main actor. iOS stops the app when a `nonisolated` one finishes a notification tap on another thread. Only a delegate that CoreUtils' `FeedbackApplicationDelegate` forwards to can be `nonisolated`.
- In SwiftUI targets importing CoreUtils, always use `CrashView` for impossible states. Never substitute `EmptyView` with an assertion.
- Require explicit per-app initializer arguments without defaults for new shared Settings features. This makes the compiler surface each app's opt-in or opt-out decision on upgrade.
- If a CoreUtils API needs improvement or forces awkward plumbing, propose improving it in CoreUtils so every app benefits. Avoid app-specific workarounds.
- If the project lacks documentation, use [projects-docs](../projects-docs/SKILL.md) to create `docs/` and record requirements and decisions as you learn them.

## Lint decisions

| Situation | Action |
| --- | --- |
| Intentional empty closure or block | Use a comment placeholder. Avoid dummy statements. |
| Protocol witness with no `await` or no throwing code | First try omitting the corresponding `async` or `throws` even if the protocol declares it. |
| Following a SwiftLint rule makes correct code less clear or safe | Keep the clearer implementation and disable the rule at the smallest practical scope. Otherwise treat rules as strong defaults. |

Try the simpler witness before disabling `async_without_await`, `unused_parameter`, or `unneeded_throws_rethrows`.

## RiviaCorp app CI

- Manage GitHub Actions in `RiviaCorp/ci` (`../ci`), even for workflows used by a single app. Maintain the reusable workflow and caller template there. Follow the rollout instructions in `../ci/docs/README.md` to register the app and workflow for automatic updates.
- Keep triggers, concurrency, permissions and app-specific settings in the app's thin caller. Pin the reusable workflow to the full validated CI commit SHA.
- For backends managed by the CI publisher, edit release build steps and runtime libraries in `../ci/callers/Dockerfile.in`. Let the publisher sync the root `Dockerfile` to `staging` because direct edits to those steps block automatic updates. Change shared Swift, Ubuntu, PostgreSQL and Railway tool versions in `../ci/callers/versions/` and shared Swift package versions in `../BackendUtils`, because the published versions replace edits made in a backend. Keep the rest of `Tests/Dockerfile` in each backend.

## Builds and tests

Before simulator builds or interaction with a simulator or test phone, load and follow [simlock](../simlock/SKILL.md) if installed. Skip this step if missing.

### Incremental builds

| Build | DerivedData |
| --- | --- |
| Same checkout across builds and review rounds | Reuse the Xcode default or one fixed `-derivedDataPath`. Never create a fresh folder per build. |
| Different compiler flags, including overlay or offline variants | Give each variant a stable folder. Switching flags in one folder recompiles the app. |
| Concurrent builds in one checkout | Use separate stable folders because xcodebuild locks its build database. |

Avoid `xcodebuild clean`. Clean only to diagnose suspected stale build output and state the symptom that justified it.

### Native tests

- Use a Swift Testing unit test target run by `xcodebuild test` for every app project and SwiftPM test targets for every package. Add a missing target before writing the first test.
- Never keep tests as `swiftc` scripts or standalone check executables. Throwaway scripts for temporary code are fine.
- For private methods, keep the production method private. If tests need access, add a clearly named internal wrapper inside `#if DEBUG` so it stays out of Release.

### Simulator and UI checks

- When runtime or visual behavior matters, exercise the affected flow in a simulator and inspect the result. Examples include UI, navigation, and lifecycle changes.
- Skip simulator testing when compilation or focused tests provide adequate verification.
- In UI reviews, inspect rendered screens on supported iPhone and iPad sizes. Report unverified device coverage.
  - Check polish, spacing, typography, touch targets, safe areas, and clipping.
  - Verify supported orientations, Dynamic Type, iPad multitasking layouts, and effective use of iPad space.

## Xcode testing for subscription-backed APIs

Use one shared main app scheme for both test modes. Never add a separate StoreKit scheme.

| Test mode | Main scheme's Debug Run action |
| --- | --- |
| Local StoreKit (default) | Enable the StoreKit configuration. Match the app's product IDs, periods, and introductory offers. |
| Sandbox Apple Account | Temporarily set StoreKit Configuration to None in Run options. Restore the configuration afterward. |

### CoreUtils and BackendUtils

- In Debug, load `XCODE_STOREKIT_TESTING_SECRET` from a Git-ignored local build configuration. Use the same value as staging for `.staging(secret:)`.
- Use `.disabled` in Release or when the local secret is absent. Keep the secret out of shared schemes, build logs, Release bundles, and production.
- Explicit Staging or Production overrides and `-appBackendURL` omit the testing secret.

### Verify the flow

1. Set the backend to Automatic. Document and verify the flow with that setting.
2. Buy a subscription locally with Xcode StoreKit. Force Premium unlocks UI but cannot produce the signed transaction required by the backend.
3. Confirm a non-billable authenticated request succeeds on staging.
4. Check that Release omits the secret. Report any step you could not verify.
