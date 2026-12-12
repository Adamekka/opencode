---
name: swift
description: When Swift.
---

# Swift preferences

- Always use Swift 6 or newer language mode for every target and Swift tool.
- Every top-level Swift type should live in its own file. If a type is used only by one parent type, nest it inside that parent type instead of giving it a separate file.
- Prefer `struct` for Swift utility and value types unless identity, inheritance, or reference semantics are required.
- Organize Swift code by feature; within each feature, group files into `Views`, `ViewModels`, `Managers`, and `Models` folders as needed, and do not create those folders when they would be empty.
- When iterating over all cases of an enum, always use `CaseIterable` with `allCases`; never hardcode an array of cases.
- When selecting behavior or values for every case of an enum, use an exhaustive `switch` without `default`; do not use ternaries that silently assign future cases to an existing branch.
- Group a type's code with `MARK` sections in its main file. Avoid scattered extensions and `Type+Feature.swift` extension files unless an extension controls visibility or there is a strong reason to split.
- When extending app features, localize new user-facing strings if the codebase already uses localization, and use its existing logging if it already uses logging. Logging serves two purposes: catching problems and bugs in production, and analyzing which features users use. Log failures and unexpected states so production problems surface, and log meaningful user actions and screen visits so feature usage can be measured. Follow the established conventions for each.
- Developer-facing text does not need to be localized.
- Call `.localized(...)` only on quoted string literals, on the same line as the literal; never on variables or computed strings, because static localization extraction cannot collect dynamic keys. When a localized string needs runtime values, use a full localized format string with `"literal %@".localizedFormat(value)` rather than string interpolation or concatenating localized fragments. Localize-Swift formats it with the in-app language's plural rules and number format; `String(format:)` would use the device language's.
- Never manually edit `Localizable.strings` files when editing Swift; leave localized keys in the Swift source for the localization workflow to collect and synchronize.
- When a long localized literal is passed inside a function call such as `Text(...)`, put `// swiftformat:disable:next wrap wrapArguments` inside the call immediately before the localized string expression, between `Text(` and the string. Never put the directive before the outer call. This keeps `.localized()` on the same line as the literal for static localization analyzers.
- In `@Observable` classes, when a property needs `UserDefaults`-backed storage, use `@ObservableUserDefault` instead of direct `UserDefaults` access.
- Test Swift code with native Xcode tests: every app project has a Swift Testing unit test target that `xcodebuild test` runs, and every package has SwiftPM test targets. When a project has none, add one before writing its first test. Never keep tests as scripts that compile sources with `swiftc` or run standalone check executables; a throwaway script for temporary code is fine.
- When tests need access to a private method, keep the production method private and expose a clearly named internal test wrapper inside `#if DEBUG` so the testing-only seam is explicit and absent from release builds.
- When Swift code imports `CoreUtils`, inspect the referenced implementation in the sibling checkout at `../CoreUtils`. Read the CoreUtils revision the app resolved, such as with `git -C ../CoreUtils show <revision>:<path>`, because the checkout's own HEAD can differ.
- For CloudKit work, use CoreUtils' CloudKit helpers and follow its CloudKit docs.
- When a project has no documentation, create it with [projects-docs](../projects-docs/SKILL.md): start its `docs/` folder and record the requirements and decisions you learn instead of leaving them undocumented.
- New shared Settings features in `CoreUtils` must require explicit per-app initializer arguments, without defaults, so updating CoreUtils exposes each app's opt-in or opt-out choice as a compile-time migration.
- When a `CoreUtils` API needs improvement or forces awkward plumbing in an app, propose an improvement to `CoreUtils` instead of adding an app-specific workaround, so all apps can benefit.
- When fixing intentional empty closure/block lint violations, use a comment placeholder instead of a dummy statement.
- In SwiftUI impossible-state branches of targets that import `CoreUtils`, always use its `CrashView` instead of an `EmptyView` with an assertion.
- Treat SwiftLint rules as strong defaults. When following a rule would make a specific correct implementation less clear or less safe, prefer the clearer code and disable that rule locally at the smallest practical scope; do not add awkward structure just to satisfy lint.
- For protocol witness methods, do not assume the implementation must repeat `async` or `throws` from the requirement. If the body does not `await` or throw, first try a synchronous and/or non-throwing witness instead of adding `async_without_await`, `unused_parameter`, or `unneeded_throws_rethrows` disables.
- Before simulator builds or interacting with a simulator or test phone, load and follow [simlock](../simlock/SKILL.md) if it is installed. Skip this step when the skill is missing.
- Build incrementally. Reuse one stable DerivedData folder per checkout (the Xcode default or a fixed `-derivedDataPath`) across builds and review rounds. Don't run `xcodebuild clean` or create a fresh DerivedData folder per build.
- Give each build variant with different compiler flags, such as an overlay or offline build, its own stable DerivedData folder. Switching flags inside one folder recompiles the whole app.
- Give concurrent builds of the same checkout separate stable DerivedData folders, because xcodebuild locks its build database.
- Clean only to diagnose a suspected stale-build failure, and state the symptom that justified it.
- For UI reviews, inspect rendered screens on supported iPhone and iPad sizes. Check visual polish, spacing, typography, touch targets, safe areas, and clipping. Verify supported orientations, Dynamic Type, and iPad multitasking layouts. Ensure iPad layouts use the available space effectively, and report any device coverage that could not be verified.
- For app changes that need runtime or visual verification, such as UI, navigation, or app lifecycle behavior, test the affected flow in a simulator and inspect the result. Skip simulator testing when compilation or focused tests adequately verify the change.
- Before the first Swift edit in a task, run `<skill-dir>/scripts/sync-tooling.sh`. Skip it for read-only work such as reviews and questions, because it upgrades tools and rewrites config files. Run it from inside the repo, where `<skill-dir>` is this skill's directory. It upgrades SwiftFormat and SwiftLint with Homebrew and regenerates `.swiftformat` and `.swiftlint.yml` from the shared configs in [Adamekka/config-files](https://github.com/Adamekka/config-files/tree/main/swift). Never edit those two files directly. Put project-specific options, such as `--exclude Vendor`, in `.swiftformat.local`, and SwiftLint keys, such as `excluded:`, in `.swiftlint.local.yml`, then rerun the script. If regenerating drops project-specific settings, move them into the `.local` files.
- After finishing a Swift edit task, run `swiftformat .` and `swiftlint` from repo root.
- Do not run formatting/linting early unless requested; run at task completion checkpoints.

## Xcode testing for subscription-backed APIs

- Use one shared main app scheme for local StoreKit and sandbox testing. Enable the StoreKit configuration by default in its Debug Run action, matching the app's product IDs, periods and introductory offers. Never create a separate StoreKit scheme. To test with a Sandbox Apple Account, temporarily set StoreKit Configuration to None in the same scheme's Run options and restore it afterward.
- Force Premium unlocks the UI but cannot produce the signed transaction the backend requires.
- For CoreUtils and BackendUtils, configure `.staging(secret:)` only in Debug with the same `XCODE_STOREKIT_TESTING_SECRET` as staging. Load it from a Git-ignored local build configuration. Keep it out of shared schemes, build logs, Release bundles and production. Use `.disabled` in Release and when the local secret is absent.
- Document and verify the flow with the backend set to Automatic. Explicit Staging or Production overrides and `-appBackendURL` omit the testing secret. Buy a subscription locally with Xcode StoreKit, confirm a non-billable authenticated request succeeds on staging, and check that Release omits the secret. Report any step you couldn't verify.
