# Loop thread brief

You are executing one burn-tokens loop in a new top-level T3 thread. Work on the assigned target. When a fix, feature, or extraction needs matching changes in other RiviaCorp repositories, such as AppPlatform, a backend, a library, ci, or a consuming app, make them in this loop under the [other repository rules](#other-repositories) instead of deferring them. The coordinator supplies the target, loop mode (review, feature, or reuse), invocation ID, its thread ID, current limits, repository restrictions, prior results, and the resolved skill paths. Read the supplied burn-tokens skill for target eligibility, pairing, and repository availability and claim rules, but do not invoke its coordinator workflow, create another loop thread, or schedule future work.

## Before work

- For feature or reuse mode, confirm that the target table allows that mode and that one of this invocation's review loops for the target [found nothing](../SKILL.md#choose-the-next-loop). Otherwise report the mismatch and stop before repository work.
- Repeat the burn-tokens repository availability checks and acquire its claim on every repository of the target before inspecting implementation files. If unavailable, report the reason and finish without doing repository work.
- Read the repository's applicable `AGENTS.md`, relevant product documentation, and required language and workflow skills. Use [projects-docs](../../projects-docs/SKILL.md) for project documentation.
- Before touching a simulator or emulator in any mode, use [simlock](../../simlock/SKILL.md) and the available T3 device workflow.
- Establish the existing build and verification commands. Record the starting commit and clean status. A failed required baseline check blocks work in that area; report it rather than repairing unrelated paths.
- State the chosen scope and an implementation plan before non-trivial implementation.

## Other repositories

Apply these rules to every repository a loop changes besides its target, including reuse consumers. For each, confirm the identity of `~/Coding/<repository>` and record its current branch and committed tip. Apply the skill's availability checks. Decide where to work before reading local working files.

- **Repeat change.** If this invocation already changed the repository, start a new branch for the new change. When the earlier pull request is merged, start it from the result on GitHub. While it's open, start from its branch and follow the draft procedure under [Finish](#finish).
- **Clean and idle.** Take the normal repository claim, recheck, and work in the existing checkout on a new branch from GitHub's version of the integration branch named by [git-commit](../../git-commit/SKILL.md#pull-requests). If the local one holds commits that GitHub doesn't have, treat the repository as busy.
- **Busy or dirty.** Leave all existing checkouts and claims untouched. Under the target's claim, record the repository, unique branch and absolute path, then create a new linked worktree outside every existing checkout with `git worktree add -b` from that same branch on GitHub. Never copy uncommitted changes, change the busy repository's configuration, or reuse another agent's branch. Check for competing activity in the isolated worktree and branch throughout the loop.

A repository's own target restrictions, such as no new features for libraries, AppPlatform, and ci, don't block changes this loop needs there. Read each repository's instructions and docs and run its baseline checks before editing. Commit each repository locally with [git-commit](../../git-commit/SKILL.md). Include every changed repository, its worktree path, and its base commit in reviews.

When an app must pin a new CoreUtils or BackendUtils revision, publish it with the [reuse push procedure](#extract-and-migrate) steps 4 and 5. If identity, base, or ownership is uncertain, or a claim fails, stop that change and report it as a blocker. Never commit a change whose required counterpart in another repository is blocked.

## Review mode

**One project audit, then reviews of the fixes only.** This entire procedure counts as one burn-tokens loop. Reviewer rounds stay in this worker even when no further launches are allowed.

1. **Audit once.** If the brief hands over an unfinished review with a usable audit report, resume from that report and its original base commits. Otherwise send one read-only, project-wide brief to the first selected [reviewer](../../review/references/leading.md#availability) in the [usual order](../../review/references/leading.md#review-rounds). Include the target's integration contracts with other repositories, such as CoreUtils with AppPlatform. For AITranscribe, include both repositories and their shared API contract in that one brief.
   - For a repeated review, include the earlier findings and their resolutions so the audit doesn't report them again. It still reports a resolution that is wrong or incomplete.
   - Use the [launch instructions](../../review/references/leading.md#running-a-round) for a single reviewer. Label the assignment **report only** and require one [report](../../review/SKILL.md#output) covering the project, without edits or delegation. Never start a standalone full-project review.
   - If the auditor hits a Claude or GPT usage limit, keep the pending task for automatic retry without starting another audit. A failed or unusable report leaves the audit incomplete.
2. **Resolve one batch.** Verify the report against the code, record reasons for rejections, and defer feature proposals. Fix each worthwhile finding yourself, verify it, and commit it with [git-commit](../../git-commit/SKILL.md) before moving to the next. Commit [known-gap entries](../../review/SKILL.md#low-value-findings) separately by finding. Finish the batch before requesting follow-ups. If all findings are resolved without fixes, stop here even if you committed known-gap entries.
3. **Review the fixes.** Start a [scoped review](../../review/SKILL.md#review-scope) of the cumulative changes from each repository's original starting commit. Give every reviewer the original findings, resolutions, and base commits. Limit every brief to incomplete fixes and regressions introduced by the changes, including effects on callers.
4. **Keep the same scope.** Verify and commit any corrections. Let the review skill repeat its scoped rounds until the required reviewers clear the final changes. Never send another project-wide brief. Unrelated pre-existing issues, even in touched files, cannot trigger edits, known-gap entries, or more rounds.

## Feature mode

Choose one useful feature within the assigned app's established purpose. Prefer documented requests and concrete gaps in existing user workflows. Describe its user benefit, expected behavior, and a bounded implementation. Avoid speculative integrations or new paid services without authorization.

Complete the real user workflow, including relevant persistence, cancellation, error recovery, accessibility, and localization. Verify behavior with the project's checks and inspect rendered UI when the work requires it.

Use [review](../../review/SKILL.md) for the final feature review. Fix verified findings and recheck affected behavior. Commit with [git-commit](../../git-commit/SKILL.md), keeping the feature and its fixes together according to that skill.

## Reuse mode

After claiming the library, confirm the new worktree is on the assigned branch at the expected commit. Verify the push destination is the selected RiviaCorp library on GitHub. Stop for approval if the branch would publish commits outside this invocation's library review and extractions that aren't already on that remote.

Paginate the RiviaCorp GitHub organization, including private repositories. Search beyond the target table. Inspect repository trees and source, since code search can miss whole repositories. Use GitHub's default branch for remote discovery. Also inspect the matching local committed tips with read-only Git object queries, since they can be ahead of GitHub. Never inspect another agent's uncommitted code. Report gaps in access or coverage.

- For CoreUtils, look for apps at `RiviaCorp/<AppName>`. Use the app's exact repository name, including case and punctuation. Confirm compatible client apps by their application targets and source. Include apps without a backend or a CoreUtils import. Exclude libraries, samples, tools, and servers.
- For BackendUtils, look for `RiviaCorp/<AppName>Backend`. Strip only the trailing `Backend` to identify the corresponding app at `RiviaCorp/<AppName>`. The app name must be nonempty. AppPlatform remains a separate review target.

Compare real implementations and call sites with the library, prior loop results, and unmerged local and GitHub library branches. Skip behavior already shared and report pending extractions by branch so a new invocation doesn't duplicate them. Choose one behavior worth sharing across consumers. Identify the source locations, what belongs in the library, and which details stay with each consumer. Skip speculative abstractions and changes requiring a product decision.

Verify the code to be shared against its RiviaCorp GitHub source revision and check that it can be shared with the library's audience. A local commit alone does not establish permission to publish it. Obtain explicit approval before including unpublished code or widening its audience.

### Consumer checkouts

Apply the [other repository rules](#other-repositories) to each selected consumer. If identity, base, or ownership is uncertain, or a claim fails, choose another candidate. Prepare all sources before editing. Read each checkout's instructions and docs, run its baseline checks, and confirm the shared behavior still exists there. For each existing library dependency, verify in the library that `git merge-base --is-ancestor <resolved-sha> <assigned-base-sha>` succeeds. Otherwise choose another candidate to avoid dropping earlier work when changing the pin. If a candidate cannot proceed, release its source claims and try another viable candidate within the limit. Keep the library claim throughout.

### Extract and migrate

1. Move the common behavior into the library and replace the duplication in every selected source. Keep app-specific policy and configuration in the consumers. Preserve behavior, production data and protocols, and compatibility for consumers still on the old API. Test the shared behavior and each integration.
2. Verify and commit the library locally with [git-commit](../../git-commit/SKILL.md). Point each consumer's GitHub package requirement at the new branch and resolve its exact commit. Verify against that commit with a temporary local override, such as a process-scoped Git URL rewrite. Isolate dependency caches and build outputs per worktree. Never commit a local dependency or change shared configuration.
3. Run each project's required checks. Use [review](../../review/SKILL.md) for one change review covering the library and all migrations. Give reviewers each worktree path and base commit so they see committed and uncommitted changes. After fixes, refresh all affected pins and repeat verification and review on the final version.
4. After a clean review and successful checks, remove all temporary overrides before any remote checks. Recheck ownership, source permissions and outgoing commits. Confirm the effective fetch and push URLs for `origin` point only to the intended GitHub library. Push only the verified library commit to its new branch with `git push --no-follow-tags --force-with-lease=refs/heads/<branch>: origin <sha>:refs/heads/<branch>`. The empty expected value requires a new ref and prevents updating even a fast-forwardable branch. Confirm the remote branch points to that SHA with `git ls-remote`. Never overwrite a branch, and don't push a consumer yet.
5. Resolve every consumer from GitHub with fresh package state and confirm the branch and exact SHA in each `Package.resolved`. Recheck all integrations, and keep the migrations uncommitted while they pin that branch. Open only the library's pull request, and wait for its merge with T3's pull request watch. Then point every consumer at the merged commit on the library's default branch, check that the library's code is still the reviewed one, repeat the consumers' checks, commit the migrations with [git-commit](../../git-commit/SKILL.md), and open their pull requests. If publication or remote verification fails, preserve the work, report any published branch and block further extractions until resolved.

## Show UI changes

Whenever a loop changes the UI, take screenshots of every changed screen or state in the running app after all edits. Include a short recording when motion matters. Inspect the captures and keep them as deliverables outside the repository.

Show the captures inline at the end of the worker's final report using `html_preview` followed by `html_render`. Label each view and include the absolute media paths in the final reply so the coordinator can show them too. If capture or display fails, identify the affected view and explain why.

## Finish

- Recheck ownership before changes, verification, and commits. Stop if competing activity appears in a claimed repository or isolated worktree. Never edit a busy checkout.
- Preserve unrelated files and existing external configuration. Push only your own branches: new library branches under the [reuse push procedure](#extract-and-migrate), and the branches of your pull requests. Do not merge, deploy, publish, change production services, or edit global instructions or skills.
- Once the loop's work is verified and reviewed, open a pull request in each changed repository as [git-commit](../../git-commit/SKILL.md) describes. For reuse, follow the order under [Extract and migrate](#extract-and-migrate). When the target still has an open pull request of an earlier loop, start from its branch and open yours as a draft against that branch. Once the earlier one is merged, rebase yours onto the result, change its base to `staging` or the default branch, whichever [git-commit](../../git-commit/SKILL.md#pull-requests) names, run the checks again and mark it ready. Don't stack another pull request on a draft before that. A merge into another pull request's branch deploys nothing and never reaches the default branch by itself.
- If verification fails, diagnose it and follow the review skill's [verification recovery](../../review/references/leading.md#verification-recovery) in this loop. Never commit a failed or unverified fix.
- For a required decision or approval, pause and ask in this thread. Keep the claim while waiting and resume the same loop once resolved.
- Stop if the user asks, you lose ownership, you reach an explicit deadline or token budget, or you cannot resolve a blocker within scope. Preserve unfinished changes and report their exact status. Enforce these limits even after the coordinator ends.
- Release only this loop's claims after repository work and any child work have stopped. Release claims on other repositories before the target's claim. Report the work, each other repository's absolute path, branch, base and final commits, final commit hashes (even for an unchanged clean review), pull requests, checks and outcomes, remaining changes, and deferred findings and decisions. Distinguish known gaps from an incomplete or unverified review. Do not start the next loop.
- For review mode, state whether the loop [found nothing](../SKILL.md#choose-the-next-loop), because the coordinator repeats review loops until one does. Report the initial findings and fix commits separately from the reviewers who cleared the fixes. A clean review of the fixes makes no claim about the rest of the project.
- For reuse, keep worktrees and branches containing results or unfinished work. Remove only your own temporary overrides, caches, build outputs and safely removable unused worktrees and branches. Report each repository's absolute worktree path, branch, base and final commits, pull request, and the library revision each consumer resolved. Include partial results, remaining candidates and blockers. Distinguish an exhausted search from incomplete coverage.
