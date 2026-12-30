---
name: release
description: Prepare an app release by verifying production, selecting its version/build, committing a release marker, and maintaining a cumulative Linear issue for changes since the last build submitted to App Store Review. Use when the user asks to release an app or invokes this skill for a feature or bug-fix release.
disable-model-invocation: true
---

# Release

Inspect and report before editing files, committing, or writing to Linear. A release request authorizes creating or updating one cumulative Linear issue. Pushing, tagging, archiving, and publishing each need a separate request.

## Identify the target

1. Read the repository instructions and relevant project docs. Inspect the worktree without editing. If it's unclear whether pending app changes belong in the release, ask one focused question and wait.
2. Read the app's version, build, bundle identifier, and platform. In Xcode, check the app target across configurations. Test targets have separate versions.
3. Identify the request and the snapshot to inspect.

| Request | Action |
| --- | --- |
| New release, including a later independent request | Prepare a new build using the [version rules](#determine-the-release). |
| Resume an unfinished release | Recover the target from task context and Git. Ask if unclear. Keep its version and build. |
| Resume with an existing release commit | Use that snapshot throughout, including for checks, review, and the end of the notes. Skip version edits and the marker commit. |
| Resumed target already in production | Report that it shipped. Further changes need a new version. |

Recheck production and the review baseline on resume. Report changes to the version decision or Linear scope before editing.

## Inspect and report the current state

### Verify store history

1. Use authenticated `asc` and the [App Store Connect queries](references/app-store-connect.md). Verify the public version and associated build, then inspect newer uploads for review, release, and TestFlight states.
2. Verify the last build actually submitted to App Store Review separately. Git markers and Linear statuses cannot establish public availability.
3. If App Store Connect is unavailable, query Apple's live public lookup by bundle identifier and relevant storefront. Report the platform, storefront, public version, and release date. Disclose that the lookup omits build numbers and private states.

### Establish production intent

- Check historical releases. Missing access or an empty public lookup cannot establish that the app never shipped.
- If the app has never shipped, ask whether this build is intended for production and wait unless the user already answered explicitly for this target.
- Keep the answer on resume. Ask again for each new target while the app remains unshipped.
- Production intent grants no publishing permission.

| Target build | Rating check and report | Legal pages |
| --- | --- | --- |
| Intended for production | Required | Required |
| Explicitly non-production, app previously shipped | Skip | Required |
| Explicitly non-production, app never shipped | Skip | Skip and report why |

### Match the history boundaries

List release markers on the current branch's first-parent history. The entire commit subject must match `^[0-9]+\.[0-9]+\.[0-9]+ \([0-9]+\)$`.

| Boundary | Marker to record before creating the target | Use |
| --- | --- | --- |
| Production | Verified public version and build | Version selection |
| App Store Review | Last submitted version and build | Start cumulative notes and tests immediately after this marker |
| Correcting a submitted target | Last qualifying submission before the target's first submission | Replace the usual review baseline |
| First included release | Earliest prepared version and build after the review baseline, or the target if none precedes it | Linear title and scope |
| Testing | Latest local release marker before the target | Retesting previously checked features |

- **Only the public version is known.** Use a Git build only for one unambiguous matching marker with no conflicting evidence. Disclose that Git supplied the build.
- **Several builds share the public version.** Require App Store Connect evidence or a user-confirmed build and commit. Never assume the newest marker shipped.
- **Confirmed no prior qualifying submission.** Use the documented initial history boundary or ask the user to establish it. Record the boundary and source in the release commit body or existing release docs for future resumes.
- **Unresolved boundary, submitted build, or marker.** Report what is known and ask one focused question before proceeding.

### Determine the release

For a new request, increment the build by one. Use the first matching row for the marketing version.

| Condition | Marketing version | Need release kind? |
| --- | --- | --- |
| Explicitly non-production | Keep the current version, even if published | No |
| App never shipped, version below `1.0.0` | Use `1.0.0` and report `Not yet in production` | No |
| App never shipped, version `1.0.0` or higher | Keep the unreleased version and report `Not yet in production` | No |
| Current version in production | Keep the major. For a feature, use the next minor with patch `0`. For a bug fix, use the next patch. | Yes |
| Unreleased feature version | Keep it, including for later bug fixes | No |
| Unreleased bug-fix version | Keep it for fixes. For a feature, use verified production's next minor with patch `0`. | Yes |

- A published version is immutable. Production targets must exceed the published version even with a higher build.
- Each new build must exceed the previous prepared build. The marketing version cannot decrease.
- Honor an explicit version and build only within these rules. Resolve conflicts with the user.
- If a kind is required and the user gave neither the kind nor a valid full version and build, ask one focused question.
- When no kind is required, infer Linear labels from the changes.

For example, another build of unreleased feature `2.1.0 (30)` is `2.1.0 (31)`. Expanding bug-fix version `2.0.4` into a feature release makes it `2.1.0`.

### Resolve Linear scope

1. Identify the app's project and owning team. Ask if ambiguous.
2. Search all release issues for the active issue covering changes after the review baseline. An earlier title or outdated notes do not disqualify it.
3. Include every prepared release in range, even local builds and builds with canceled issues.

## Release prerequisites

Run these checks read-only against the target snapshot. A failed or unverifiable required check blocks version changes, commits, and Linear writes unless its reference gives an exception.

- [Current dependencies in the app, its backend, AppPlatform and BackendUtils](references/dependencies.md)
- [App and CoreUtils localization](references/coreutils-localization.md)
- [CloudKit schema deployment to production](references/cloudkit-schema.md)
- [Backend promotion to production](references/backend-promotion.md)
- **App Store rating request** only when required by [production intent](#establish-production-intent).
  - Require a native StoreKit review request reached through normal app use. A ‘Rate This App’ link in Settings or any other link to the App Store review page does not count.
  - Trace a normal user flow through any shared helpers to the actual request. Unused helpers and debug-only calls do not count.
  - The prompt need not appear. Report the trigger and source location, or state that the request is missing or unverifiable.

## Preflight report

Before making changes, report all of the following.

- Production and every known version and build outside production, including Git, store, and Linear states for builds after production.
- Review baseline, included builds, and previous prepared release used for retesting.
- Current app configuration, changes since the latest marker, and proposed target when known.
- Applicable prerequisite results, legal-page requirement or explicit skip reason, sources checked, uncertainty, and unavailable access.

## Prepare the release notes

1. Read all commits after the review baseline through the target changes. Inspect bodies, files, and docs when subjects are insufficient.
2. Describe combined behavior across builds, including reversions and follow-up fixes.
3. Follow [Write text in Linear](../linear/SKILL.md#write-text-in-linear) and the [release issue format](references/release-issue.md) for the title, description, and feature tests.

## Update the app's website legal pages

Use the [production intent table](#establish-production-intent). When skipped, report why without claiming verification. Otherwise follow these steps even for unreleased builds.

1. In `/Users/adamekka/Coding/riviacorp.com`, read the repository instructions and `docs/README.md` with [projects-docs](../projects-docs/SKILL.md).
2. Compare terms of use and privacy policy with the target source, resolved dependencies, and backend behavior.
   - Check permissions, data collection, external services, storage and deletion, subscriptions, user content, and feature limits.
   - Resolve material unknowns with the user before describing practices or legal commitments.
3. Correct affected pages. Preserve public URLs. Change dates only when text changes. Maintain existing build-verification records even when wording stays accurate.
4. Run relevant website build and link checks. Review the final text. Commit only related website changes separately from the app marker.
5. Report the website commit and covered build, or confirm the existing pages remain accurate. Follow website deployment rules and publishing authorization. Report publication blockers. A local change cannot prove publication.

## Commit and maintain the release issue

### Review and commit

1. Update version and build in the canonical configuration and all applicable app configurations. Preserve unrelated target settings and production data. Skip this edit if the marker exists.
2. Use [git-commit](../git-commit/SKILL.md) for relevant configured checks. Inspect the final diff, resolve in-scope failures, and honor repository review requirements.
3. Run a [review](../review/SKILL.md) round before committing or updating Linear **for every build**, including non-production builds and resumes with a marker.
   - Cover the exact snapshot, cumulative changes, version and build settings, applicable [prerequisites](#release-prerequisites), notes, test coverage, and required legal work.
   - Fix authorized, verified findings and rerun affected checks. Preserve preflight blockers and publishing limits. Never silently change a recorded snapshot.
   - Stop and report unresolved findings or required decisions.
4. If the marker is missing, commit only release changes. Use the exact subject `version (build)`, such as `2.1.0 (30)`. This overrides Conventional Commits so history searches find the marker. Keep the verified model-author trailer.

### Maintain one cumulative issue

| Situation | Action |
| --- | --- |
| Active issue in scope | Update the original title, included releases, cumulative summary, and tests. Remove a [release block](references/release-issue.md#block-a-build) that names an earlier build. Preserve assignee, status, priority, and unrelated labels. |
| No active issue in scope | Create one in the resolved project and team with the defaults below unless explicitly overridden. |
| Accidental duplicate | Consolidate unique content into the original. Delete the obsolete duplicate only on request and verify deletion separately. |
| Canceled or historical issue | Leave unchanged. |

Merge overlapping tests and apply the [retesting rules](references/release-issue.md#preserve-verified-feature-tests).

| New issue field | Default |
| --- | --- |
| Status | Resolve `Ready for Testing` in the owning team. Ask if unavailable. |
| Assignee | Resolve and assign the authenticated user, `me`. |
| Priority | High, Linear priority `2` |
| Labels | Inspect active team labels. Infer existing labels from release kind and changes. Respect exclusive groups. |

### Verify and report

Read the issue back and verify the following.

- Project, target and first included version and build in the title, status, assignee, priority, and labels.
- Verified review baseline, included versions, complete cumulative description, and build checkboxes.
- A picture or video for every test that has something to see, placed directly below its sentence.
- Only the parts of the [release issue format](references/release-issue.md), with operational details excluded.

Keep the operational report in chat.

- Give production, review baseline, target and included versions and builds, commit hash, issue link, review and check results, and legal completion or skip reason.
- By feature and build, list each changed checkbox with both states, each addition with its state, and each removal with its previous state.
- Give concrete retest reasons for reopened items. Group identical reasons if useful. Explicitly say when nothing changed, was added, or was removed.

### Recover from failures

- After a failed or uncertain operation, inspect actual Git and Linear state before retrying. Resume without another increment, duplicate commit, or duplicate issue.
- If the commit succeeded but Linear failed, keep the commit and report the remaining issue blocker.
