---
name: swift
description: When Swift.
---

# Swift preferences

Use Swift 6 or newer language mode for every target and Swift tool. In RiviaCorp repositories, also follow [rivia-apps](../rivia-apps/SKILL.md).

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

## Failures

- `assertionFailure` does nothing in Release. Report the failure through the project's alerts beside it.
- Use `try?` only when every error it can hide is an expected outcome. Otherwise catch the error and report it.
- Keep async `UNUserNotificationCenterDelegate` callbacks on the main actor. iOS stops the app when a `nonisolated` one finishes a notification tap on another thread.

## Project docs

If the project lacks documentation, use [projects-docs](../projects-docs/SKILL.md) to create `docs/` and record requirements and decisions as you learn them.

## Lint decisions

| Situation | Action |
| --- | --- |
| Intentional empty closure or block | Use a comment placeholder. Avoid dummy statements. |
| Protocol witness with no `await` or no throwing code | First try omitting the corresponding `async` or `throws` even if the protocol declares it. |
| Following a SwiftLint rule makes correct code less clear or safe | Keep the clearer implementation and disable the rule at the smallest practical scope. Otherwise treat rules as strong defaults. |

Try the simpler witness before disabling `async_without_await`, `unused_parameter`, or `unneeded_throws_rethrows`.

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
