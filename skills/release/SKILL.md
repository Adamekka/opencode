---
name: release
description: Prepare an app release by verifying production, selecting its version/build, committing a release marker, and maintaining a cumulative Linear issue for changes since the last build submitted to App Store Review. Use when the user asks to release an app or invokes this skill for a feature or bug-fix release.
disable-model-invocation: true
---

# Release

Each new release request produces a new build. For a target explicitly not intended for production, keep the current marketing version and increment only the build. Otherwise, keep an existing unreleased marketing version unless a bug-fix release is being expanded into a feature release. Maintain one active cumulative Linear release issue for changes after the last build submitted to App Store Review, including earlier prepared builds in that range. Inspect and report the current state before making release changes.

## Inspect and report the current state

- Read the repository instructions and relevant project documentation. Inspect the worktree without editing. If pending app changes might belong in the release but their inclusion is unclear, ask one focused question and wait.
- Read the app's actual version, build, bundle identifier, and platform. For Xcode, identify the app target and its version settings across configurations; test-target versions are separate.
- Use the authenticated `asc` CLI as described in [App Store Connect queries](references/app-store-connect.md) to verify the publicly available version and its associated build. Also inspect newer uploads and their review, release, and TestFlight states. Verify the last build actually submitted to App Store Review separately from production.
- If App Store Connect access is unavailable, query Apple's live public App Store lookup by the app's bundle identifier and relevant storefront. Identify the platform and storefront checked. Report the public version and release date, and disclose that the lookup does not expose its build or private release states. Do not substitute Git markers or Linear statuses for evidence of public availability.
- Establish whether the app has ever been in production, including historical releases. A missing public lookup result or unavailable store access does not establish that it has never shipped. If it has never been in production, ask whether this target build is intended to go to production and wait, unless the user has already explicitly answered for this target. A yes keeps the legal-page workflow unchanged; a no uses build-only versioning and skips the entire legal-page section below. Apps with any prior production release always keep that section, even when the target build is unreleased. Preserve the answer when resuming the same target; ask again for a new target while the app has never shipped. Production intent does not authorize publishing.
- Enumerate release commits on the current branch's first-parent history whose entire subject matches `^[0-9]+\.[0-9]+\.[0-9]+ \([0-9]+\)$`. Match the production version/build to its release commit. When only the public version is available, use a Git build only if that version maps unambiguously to one release marker and no other evidence conflicts; state that Git supplied the build. If multiple builds share that version, require App Store Connect evidence or a user-confirmed build and commit. Never assume the newest same-version marker is production.
- Match the last submitted version/build to its first-parent release marker. Use this as the exclusive start of the Linear notes and tests. For a correction to a target already submitted, use the last qualifying submission before that target was first submitted. Ask if the submitted build or its Git marker cannot be resolved for the target.
- Resolve the app's Linear project and owning team. Reuse the active issue covering changes after the review baseline, even if the title names an earlier build or its notes still include older changes. Include every prepared release in the range, including locally prepared builds and builds with canceled issues. List the Git, store, and Linear states of known builds after production in the preflight report. Ask if the Linear destination is ambiguous.
- Complete the release prerequisites below before release changes.
- Before updating files, committing, or changing Linear, report:
  - what is in production, and every known version/build not in production with its state
  - the App Store Review baseline and the builds included in Linear
  - the current app configuration and the changes after the latest release marker
  - the previous prepared release used as the testing baseline for existing checked features
  - CoreUtils freshness, localization results, CloudKit production schema deployment status, and backend promotion status
  - the sources checked, any uncertainty or unavailable access, the proposed target when known, and whether legal-page work is required or explicitly skipped

  If a required history boundary cannot be resolved, report what is known and ask one focused question before release changes.

## Release prerequisites

Run these read-only checks before release changes and include their results in the current-state report. Each one stops the release before version changes, commits, or Linear writes when it fails or cannot be verified, unless its reference states an exception.

- [CoreUtils and localization](references/coreutils-localization.md)
- **App Store rating request** — check and report only when the target build is intended for production, regardless of the app's release history.
  - Trace at least one normal user flow through any shared helpers to the actual rating request. For a resumed release with an existing commit, use that snapshot.
  - Unused helpers and debug-only calls do not count. The prompt does not need to appear.
  - Report the trigger and source location, or state that the request is missing or unverifiable.
- [CloudKit schema deployment to production](references/cloudkit-schema.md)
- [Backend promotion to production](references/backend-promotion.md)

## Determine the release

- Distinguish a new release request from resuming the same unfinished release. A resume keeps its target version/build. Recheck production and the review baseline, and report any change in the version decision or Linear scope before editing. If the release commit already exists, end the notes at that commit and skip the version update and commit steps. If the target is already in production, report that it shipped; more changes need a new version. If the unfinished target can't be recovered from task context and Git, ask.
- Before making a new marker, record the production version/build for version selection, the review baseline and earliest included version/build for Linear, and the latest local release marker for retesting.
- If you confirm there is no qualifying prior App Store Review submission, use the initial history boundary from project documentation or ask the user to establish it. Record the boundary and its source in the release commit body or existing release documentation so a resume can recover it. If there is no earlier included release marker, the target is the first included release.

A new release request increments the build by one. Choose the marketing version from the first matching row:

| Target | Marketing version | Release kind needed |
| --- | --- | --- |
| Explicitly not intended for production | Keep the current version, even if it is in production | No |
| App never in production; report `Not yet in production` | Keep the existing unreleased version | No |
| Current version is in production | Feature: next minor, patch `0`. Bug fix: next patch. Keep the major. | Yes |
| Current version is an unreleased feature release | Keep it, including for later bug fixes | No |
| Current version is an unreleased bug-fix release | Keep it for bug fixes. A feature release changes it to the verified production version's next minor, patch `0`. | Yes |

For example, another build of unreleased feature release `2.1.0 (30)` is `2.1.0 (31)`, and expanding unreleased bug-fix release `2.0.4` into a feature release makes it `2.1.0`.

- A marketing version published to production is immutable. A target intended for production never reuses it, even with a higher build, and needs a marketing version greater than production.
- Every new release request needs a marketing version no lower than the previous prepared one and a strictly greater build.
- An explicit version/build from the user wins only when these rules allow it. Resolve conflicting version information with the user instead of guessing.
- Where the table needs a release kind and the user supplied neither the kind nor a valid full version/build, ask one focused question. When no kind is needed, infer Linear labels from the actual changes.

## Prepare the release notes

Read all commits after the review baseline through the target changes or the recorded target marker on a resume. Describe the combined behavior across the included builds, accounting for reversions and follow-up fixes. Inspect commit bodies, changed files, and relevant documentation when subjects alone do not explain the result.

Use [Write text in Linear](../linear/SKILL.md#write-text-in-linear) to draft and edit the title, description, and feature test list in the [release issue format](references/release-issue.md).

## Update the app's website legal pages

Skip this entire section only when the app has never been in production and the user explicitly says this target build is not intended for production. Report that legal-page work was skipped and why; do not claim the pages were verified. All other prepared releases must include a review of the app's terms of use and privacy policy in `/Users/adamekka/Coding/riviacorp.com`. Use the exact target build's source, resolved dependencies, and backend behavior, including builds not yet in production. On a resumed release, use its recorded snapshot rather than later worktree changes.

Read the website's repository instructions and `docs/README.md` using the `projects-docs` skill. Update the affected legal pages when the build changes their accuracy, including permissions, data collection, external services, storage/deletion, subscriptions, user content, and feature limitations. Preserve existing public policy URLs. Resolve material unknowns with the user rather than inventing practices or legal commitments. Update document dates only when their text changes, and maintain any existing build-verification record even when no legal wording changes.

Run the website's relevant build and link checks, review the final text, and commit its changes separately from the app release marker. Do not include unrelated website changes. Report the website commit and the build it covers, or explicitly report that the existing pages remain accurate. Website deployment follows the website's own instructions and the release request's publishing authorization; a local update is not evidence that the public pages have changed. Report any remaining publication blocker.

## Commit and maintain the release issue

1. Update the app's version/build in its canonical configuration and all applicable app configurations. Preserve unrelated target settings and production data.
2. Load the `git-commit` skill and perform the configured checks relevant to the committed changes. Inspect the final diff and resolve failures within scope before committing. Honor the repository's review requirements.
3. Use the `review` skill for a review round before committing and updating Linear, for both production-intended and non-production builds. Review the exact target snapshot and cumulative changes, version/build settings, all [release prerequisites](#release-prerequisites), release notes and test coverage, and legal-page work when required. Fix verified findings within the authorized scope and rerun affected checks; keep the preflight blockers and publishing permissions unchanged. Stop and report unresolved findings or required decisions instead of claiming the release is ready. For a resume with an existing release commit, review that recorded snapshot without silently changing it or skipping the review.
4. Commit only the release changes with the exact subject `version (build)`, for example `2.1.0 (30)`. This release marker intentionally overrides the usual Conventional Commit subject format so future releases can find the history boundary. Preserve the `git-commit` skill's verified model-author trailer requirement.
5. Maintain one active cumulative Linear release issue in the resolved app project and team. Search all release issues for an active issue covering changes after the review baseline. Update that original issue's target title, included releases, cumulative summary, and test list. Apply the [retesting rules](references/release-issue.md#preserve-verified-feature-tests) to its checked items; preserve assignment, status, priority, and unrelated labels. Merge overlapping feature tests instead of duplicating them. Create a new issue only when no active issue covers changes after the review baseline. The release request authorizes creating or updating this cumulative issue. Leave canceled and historical issues unchanged. When correcting an accidentally created duplicate, consolidate its unique content into the original issue and delete the obsolete duplicate when the user requests deletion. Apply these defaults to a newly created issue unless the user explicitly overrides them:
   - Status: resolve `Ready for Testing` in the app's team. If it is unavailable, ask instead of choosing another status.
   - Assignee: resolve and assign the authenticated user, `me`.
   - Priority: High, Linear priority `2`.
   - Labels: inspect the team's available active issue labels and infer applicable labels from the release kind and actual changes. Use existing labels and respect exclusive label groups. When correcting an existing release issue, preserve unrelated labels.
6. Read the issue back to verify its project, target and first included version/build in the title, verified review baseline in the description, included versions, complete cumulative description, build checkboxes, status, assignee, priority, and labels. Confirm the description contains only the four release-note sections and no operational details excluded by [Linear release issue](references/release-issue.md). Verify any requested obsolete-issue deletion separately. Report the production, review baseline, target and included versions/builds, commit hash, issue link, review and verification results, and legal-page completion or the explicit skip reason. In chat, report every checkbox state change by feature and build with its before/after state, every added checkbox with its state, and every removed checkbox with its previous state. Give the concrete retesting reason for each completed item reopened; group identical reasons when useful. Explicitly say when no checkboxes changed, were added, or were removed. Keep this operational report out of Linear.

If an operation fails or has an uncertain outcome, inspect the actual Git/Linear state before retrying. Resume the same release without incrementing again or duplicating a commit or issue. If the commit succeeded but Linear failed, preserve the commit and report the remaining issue-update blocker. A later independent release request creates a new build and follows the marketing-version rules above. Pushing, tagging, archiving, and publishing require their own request.
