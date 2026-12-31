---
name: rivia-apps
description: When working in any RiviaCorp repository, such as an app, backend, shared library or ci.
---

# RiviaCorp apps

These rules apply to every RiviaCorp repository. Its own `AGENTS.md` and docs hold product behavior and exceptions. Follow [swift](../swift/SKILL.md) for Swift code, tooling, builds and tests.

| Work | Also follow |
| --- | --- |
| App startup, account, settings, onboarding, notifications, backups, widgets or links that open the app | [CoreUtils in apps](references/coreutils.md) |
| User-facing text, log events or screens | [Localization and logging](references/localization-and-logging.md) |
| Subscriptions, or a backend request that needs one | [StoreKit testing](references/storekit-testing.md) |
| Backend code, configuration, migrations or tests | [Backends](references/backends.md) |
| Trial pages, paywalls and onboarding purchase steps | [rivia-paywall](../rivia-paywall/SKILL.md) |
| Setting up a new app, when the user asks for it | [new-swiftui-app](../new-swiftui-app/SKILL.md) |

## Shared libraries

- When importing `CoreUtils`, inspect the referenced implementation in `../CoreUtils` at the app's resolved revision. Use `git -C ../CoreUtils show <revision>:<path>` because the checkout's HEAD can differ. Without that checkout, use the resolved SwiftPM one. Start with its `docs/README.md`.
- If a CoreUtils API needs improvement or forces awkward plumbing, propose improving it in CoreUtils so every app benefits. Avoid app-specific workarounds.
- Require explicit per-app initializer arguments without defaults for new shared Settings features. This makes the compiler surface each app's opt-in or opt-out decision on upgrade.
- For CloudKit, use CoreUtils helpers and follow its CloudKit docs.
- In SwiftUI targets importing CoreUtils, always use `CrashView` for impossible states. Never substitute `EmptyView` with an assertion.

## Compatibility

- Welcome source-level API breaks when the compiler exposes the required caller migrations; do not add compatibility shims solely to keep existing callers compiling.
- Preserve runtime compatibility for production apps, including when they adopt an update. Preserve existing persisted data and protocols shared by app versions; any migration must keep production compatible throughout rollout.
- Before preserving compatibility for persisted data, settings, or protocols, check whether the code that wrote them has shipped; never assume it has. Use the release tooling available, such as `asc` for App Store Connect, to find the newest App Store and TestFlight builds, then check whether the code is in the history of the commits those builds came from. Code in no released or beta build has no production data: change its formats freely, without migrations or compatibility paths. Data on development devices does not need to be kept.

## Unreleased builds

When a change breaks data, settings or protocols of an app build that was prepared or sent to TestFlight but not released, that build must never be released. When you commit the change, add the [release block](../release/references/release-issue.md#block-a-build) to the build's Linear release issue. This needs no separate approval. Without the `release` skill or a release issue for that build, tell the user which build must never be released instead.

## Failures that reach the user

Here the user is whoever runs the app, not its customers.

- In apps using CoreUtils logging, AppPlatform alerts the user when an app logs an `error` event name for the first time, or when far more sessions than usual log an `error` or `warning`. Give each cause that needs attention its own `error` event name. A new cause logged under an existing name alerts nobody until it spikes.
- In backends, `logger.error` and `logger.critical` alert nobody. Send failures that need the user through BackendUtils' Discord webhook.
- Log an `error` event or send an alert beside every `assertionFailure`, because it does nothing in Release.

## CI and backend versions

- Manage GitHub Actions in `RiviaCorp/ci` (`../ci`), even for workflows used by a single app. Maintain the reusable workflow and caller template there. Follow the rollout instructions in `../ci/docs/README.md` to register the app and workflow for automatic updates.
- Build a check that guards a merge, a deployment or a promotion to production into the shared workflows there, for every repository that needs it. An example is comparing Railway settings with production. Never keep it as a script in one repository or as steps in its docs, and never remove an automatic check before its replacement runs. Lefthook's checks stay as they are, including the complete server tests before a push.
- Keep triggers, concurrency, permissions and app-specific settings in the app's thin caller. Pin the reusable workflow to the full validated CI commit SHA.
- Pin GitHub Actions to immutable full commit SHAs rather than mutable version tags, and include the corresponding release version in a trailing comment so updates remain secure and readable.
- For backends managed by the CI publisher, edit release build steps and runtime libraries in `../ci/callers/Dockerfile.in`. Let the publisher sync the root `Dockerfile` to `staging` because direct edits to those steps block automatic updates. Change shared Swift, Ubuntu, PostgreSQL and Railway tool versions in `../ci/callers/versions/` and shared Swift package versions in `../BackendUtils`, because the published versions replace edits made in a backend. Keep the rest of `Tests/Dockerfile` in each backend.

## Deployments

- Wait for a deployment with one time-limited script that tracks the pushed commit in the target service and environment.
- Stop on failure or timeout. Once the intended commit is live, run the service's health checks once.

## Reviews

When a review covers a RiviaCorp repository, check these rules too.

- For paywalls and onboarding purchase steps, apply [rivia-paywall](../rivia-paywall/SKILL.md). Include the applicable offer states and available evidence in the reviewer brief. Flag missing verification separately from demonstrated defects.
- Flag silent new failure paths and events combining unrelated causes under one name. Check each failure event against the [failure event rules](references/localization-and-logging.md#failure-events).
