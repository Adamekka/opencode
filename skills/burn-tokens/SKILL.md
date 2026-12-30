---
name: burn-tokens
description: Use ONLY when explicitly invoked to review and fix the configured RiviaCorp projects, then build app features or extract reusable code into CoreUtils and BackendUtils and migrate consumers. Each loop runs in a fresh T3 thread.
disable-model-invocation: true
---

# Burn tokens

Run only on explicit invocation. Creating or editing this skill starts no workers.

**One loop means one worker launch.** In [review mode](references/loop-thread.md#review-mode), the worker gets one project audit and resolves its findings in one batch. Only the resulting changes go to the [review skill](../review/SKILL.md) for scoped reviewer rounds.

| Thread | Responsibility |
| --- | --- |
| Coordinator (invoking thread) | Select targets, enforce launch limits, start workers, and report. Do no implementation work. |
| Worker (new top-level T3 thread) | Execute one [loop](#loop-scope), enforce its limits, release its claims, and report. Never start the coordinator or another loop. |

## Targets

**Start only targets the user names.** Run all of them only when the user says so. If they name none, check [availability](#repository-availability), tell them which targets are free and ask which to start. Never pick targets for them.

Start each selected target in review mode and repeat review loops until one [finds nothing](#choose-the-next-loop).

| Target | After a review loop finds nothing |
| --- | --- |
| AITranscribe + AITranscribeBackend | Features for AITranscribe only |
| Alarm | Features |
| aso-tool | Features |
| web-browser | Features |
| WifiAnalyzer | Features |
| AppPlatform | Stop |
| ci | Stop |
| CoreUtils | Reuse from `RiviaCorp/<AppName>` |
| BackendUtils | Reuse from `RiviaCorp/<AppName>Backend` |

- **AITranscribe pair.** Every loop owns both repositories. One audit covers both. Check availability, claim, and watch both. The pair requires both to be available.
  - Start in AITranscribe and access AITranscribeBackend by resolved path.
  - Extend the backend only as needed for the app feature. Never develop standalone backend features.
- **AppPlatform, ci, and libraries.** Allow bug fixes and worthwhile review improvements, including refactoring. No new features. This limits only loops that target them, not changes another loop needs there.
- **Library selection.** Include migrations of source repositories, even outside the table. Honor explicit exclusions.
- **Cross-repository changes.** When a loop's work needs matching changes in other RiviaCorp repositories, the loop makes them under the [other repository rules](references/loop-thread.md#other-repositories) instead of deferring them. Migrations and other cross-repository changes stay in the originating loop and never add a target or the other half of the pair.

## Loop counts

Honor the user's selection, priorities, and limits. Require at least one limit before launching. If none is given, ask after the targets are chosen. If a requested limit cannot be measured or enforced, stop and report why.

| Limit | How to apply it |
| --- | --- |
| Loop count | Apply separately to each selected target. |
| Explicit total across targets | Cap launches across the whole run. |
| Time limit | Pass an absolute deadline to workers. |
| Explicit token budget | Divide among concurrent loops only when the runtime can measure or enforce it. Never invent a budget or claim access to remaining subscription quota. |

- Count each worker launch once against all applicable counts, including in-flight workers.
- The audit, fixes, verification retries, commits, and reviews of those fixes all stay in one worker, even when no launches remain. Reviewer calls never count as worker launches.
- Each feature or extraction with its migrations costs one more loop.
- `$burn-tokens one loop` limits each selected target to one review worker. It doesn't select any targets. The pair uses one worker.

## Repository availability

The coordinator checks before **each** launch, including repeats. The worker repeats the checks before inspecting implementation files or running other repository commands. For other repositories a loop changes, apply the [other repository rules](references/loop-thread.md#other-repositories).

### Check each repository

1. Confirm the identity of the existing `~/Coding/<repository>` checkout for each target and other repository a loop changes. Report and skip missing or ambiguous repositories. Never clone or substitute.
2. Resolve the real path and Git common directory. Treat worktrees, symlinks, and separately registered checkouts of the same repository as one target.
3. Map projects by canonical path and identity. Paginate `t3_project_list` and `t3_thread_list` with `allProjects: true` and `includeSubagents: true` on the thread list.
4. Include preparing, queued, starting, running, and waiting threads. Read ambiguous threads for checkout and pending work. Check available process and session ownership metadata outside T3 too.
5. Check claims, ownership locks, and Git status. A clean checkout or absent claim alone cannot establish inactivity.

### Decide whether to proceed

| Evidence | Decision |
| --- | --- |
| This invocation's coordinator, the worker checking its own target, or that worker's delegates (including reviewers) | Exclude from competing activity. |
| Cross-repository change and its reviewers | Exclude only for that repository when the originating target's live claim identifies their separate worktree and branch and all their work stays there. |
| Any other active or pending agent, including another loop in this invocation | Skip the whole target, even on different files or worktrees. |
| Another loop's claim or an ownership lock | Skip the whole target. Recognize an existing claim as your own only by matching ownership token. |
| Staged, unstaged, or untracked changes before starting | Skip. Never adopt, stash, or discard them. |
| Uncertain activity | Skip and report the uncertainty. |

Only [isolated cross-repository changes](references/loop-thread.md#other-repositories) may overlap other work in a repository. Never launch overlapping targets, including either member of the pair.

### Claim and release as the worker

1. After availability checks, use atomic `mkdir` to create `burn-tokens.lock` inside each repository's resolved Git common directory. Claim the pair in alphabetical order.
2. Record thread ID, invocation ID, and a unique ownership token inside each claim. If a claim exists or creation fails, release claims already acquired and skip the target.
3. Recheck activity after acquisition and before edits, verification, and commits. Claims coordinate across worktrees but cannot detect other agents on their own.
4. If a competitor appears, stop repository work, preserve changes, and report the collision.
5. On completion or interruption, remove only claims matching this loop's token after work stops. Never steal or expire a claim based on age. Investigate uncertain ownership before removal.

## Coordinator

### Choose the next loop

1. Track each target's mode, last result, commits, verification, deferred decisions, and skip reason.
2. Give every available selected target a turn before repeating any. Different idle repositories can run concurrently within capacity.
3. Keep each target in review mode, with a new project audit per loop, until one loop finds nothing. A loop finds nothing when its audit is complete, verification succeeds and no finding led to a fix. It still qualifies if findings were rejected, documented as known gaps or deferred as feature ideas. A loop that made fixes never qualifies, even after a clean review of those fixes.
4. Once a loop finds nothing, advance according to [Targets](#targets) and keep that mode for the rest of the invocation.
5. Resume a blocked, incomplete, or unverified review instead of starting a new audit. Retry only after the cause clears and within launch limits. If its audit already returned a usable report, pass its findings, original base commits and progress to the next worker.
6. Check availability and limits before each launch. Keep launching eligible targets while capacity allows. When none can launch now, [wait](#wait-for-a-claim-change) only if a worker could enable another launch. Otherwise [stop](#stopping-and-reporting).

### Launch a worker

| Mode | Launch setting |
| --- | --- |
| Review or feature | `workspaceStrategy: { type: "root" }` |
| Reuse | `workspaceStrategy: { type: "worktree", branch, baseRef, startFromOrigin: false }` |

For reuse, give each extraction a new library worktree and unique branch. Base it on this invocation's verified library commit from the review loop that found nothing or the latest successful extraction.

1. Resolve the T3 project by exact checkout path. For an unregistered checkout, use `t3_project_create` with explicit `workspaceRoot` and `createWorkspaceRootIfMissing: false`.
2. Prepare a self-contained brief with all of the following.
   - Contents of [loop-thread.md](references/loop-thread.md) and resolved paths to this skill and [review](../review/SKILL.md).
   - Target, mode (review, feature, or reuse), invocation ID, coordinator thread ID, remaining limits, repository restrictions, and relevant prior results. Never restrict the cross-repository changes the worker's work needs.
   - For a repeated review, the findings from this invocation's earlier review loops of the target and how each was resolved.
   - For feature or reuse, the result of this invocation's review loop that found nothing.
   - For reuse, expected branch and base SHA, each migration's path, branch and commit, remaining candidates, and blockers.
3. Start a **new top-level thread per loop** with `t3_thread_launch`. Pass the complete brief as `message` in that same call, along with the target `projectId` and the mode's launch setting. Inherit the current model and execution permissions.
4. Retain one `clientRequestId` per launch for any uncertain retry. Never reuse a thread, substitute a delegate, or bypass a busy target.

### Wait for a claim change

Wait only when an in-flight loop from this invocation could enable another allowed launch by finishing its turn or freeing capacity. A loop awaiting a user answer stays in flight. Its user replies in that thread without waking the coordinator.

1. Start a background Bash command with `run_in_background` and `timeout: 3600000`.
   - Every 60 seconds check each in-flight repository's lock directory. Watch only target claims because claims on other repositories can change.
   - Write out each path explicitly because zsh does not word-split unquoted variables.
   - Allow 10 minutes per launch, then exit if a watched claim disappears or belongs to another thread.
2. Register the watcher with `t3_background_wait` so the coordinator shows as waiting, then end the turn. If unavailable, run the same watcher in the foreground with the longest allowed timeout.
3. Handle the wake according to the table. Never repeatedly call `t3_thread_wait`, inspect loop progress, or create timers.

| Event | Coordinator action |
| --- | --- |
| Claim change | Confirm the original thread finished before advancing. Read only the finished loop's final result. Resume eligible launches within limits. |
| Timeout | Re-arm without reading threads. |
| Possible stopped worker with a lingering claim | Use at most one `t3_thread_list` call per hour to catch these workers. |

## Loop scope

Use [review](../review/SKILL.md) with its default reviewers for scoped reviews of fixes, features, or extractions and their migrations. Respect ownership and invocation limits throughout.

### Review

Follow the [worker's review procedure](references/loop-thread.md#review-mode). Request one report-only audit of the project per loop. Never start the standalone full-project review workflow from burn-tokens.

### Feature

- Choose one coherent app feature from documented direction, known needs, and workflow gaps, including review findings.
- Follow applicable feature selection and clarification rules. Explain the user benefit and scope before editing. Defer unresolved product decisions.
- Complete the feature, review, and fixes. After success, keep feature mode for further allowed loops.

### Reuse

- Move one shared behavior into the selected library and migrate its sources under the [reuse rules](references/loop-thread.md#reuse-mode).
- After success, keep reuse mode. Only a complete search with no worthwhile work left exhausts a library.
- Report access, ownership, or decision blockers. Retry only after they clear.

## Stopping and reporting

Continue while worthwhile work can proceed. Never invent defects, add filler features, churn code, or repeat clean reviews of unchanged code to spend tokens.

| Condition | Action |
| --- | --- |
| One loop requested | End once each selected target has launched or been skipped. |
| Launch count or time limit reached | Stop launching. In-flight loops finish independently or stop at their deadline. |
| All selected targets busy, blocked, unavailable, or exhausted | End when no further launch is possible. Never poll busy repositories. |
| Complete rotation without worthwhile work that can proceed | Stop. Advancing to feature or reuse mode counts as progress even after a clean first pass. |
| Explicit user stop | Stop launches and safely stop only this invocation's workers and delegates as described below. |

On explicit stop, use `t3_thread_interrupt` for top-level workers and `task_cancel` for their delegates. Preserve unfinished changes. Release their claims only after work stops. Never interrupt unrelated agents.

Stop the watcher before final handoff. Never create recurring schedules.

- Report each returned thread link with target and mode, plus skipped repositories and reasons.
- For loops finished during coordination, include commits, verification, remaining changes, and blockers. Distinguish clean passes from incomplete or unverified reviews.
- Include every open pull request, in the order to merge them, and absolute worktree paths. Later finishes report in their own threads.
- End the coordinator's report by showing [UI changes](references/loop-thread.md#show-ui-changes) from finished loops inline, grouped by app. Reuse the workers' captures and report any gaps. Do not wait for outstanding loops to collect visuals.
