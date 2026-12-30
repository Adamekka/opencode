---
name: git-commit
description: When git.
---

# Git commit

- Amending unpushed commits is fine and does not require additional approval.
- Always use rebase rather than merge when integrating or updating branches; do not create merge commits.
- When a request includes multiple independent pieces of work, split each completed piece into a separate commit as work progresses so each change remains easy to review; never include unrelated worktree changes.
- For independent fixes in a multi-task request, prefer assigning subagents separate Git worktrees so they can implement and commit in parallel; integrate completed work with rebase or cherry-pick rather than merge commits.
- When committing fixes or refinements, whether the user requested them or a review found them, to a feature that is not yet pushed, amend the original feature commit instead of creating a separate fix commit. To amend an earlier commit while preserving later work, commit with `git commit --fixup=<sha>` and run `GIT_SEQUENCE_EDITOR=true git rebase --autosquash <sha>~1`; agents cannot drive the editor an interactive rebase opens. Existing approval requirements for rewriting published history still apply.
- To undo a commit that is not yet pushed, drop it with `git rebase --onto <sha>~1 <sha>` instead of adding a commit that cancels it out, even when the user says "revert". Check the remote first. For a pushed commit, ask the user whether it is OK to rewrite published history, which needs a force push. If they agree, drop it the same way. Otherwise use `git revert`.
- When unpushed history already holds a feature followed by a trail of fix commits, squash it to one commit per feature before handing off. Group each fix with the feature it fixes, using contiguous ranges so every resulting commit is a state the code was actually in; when fixes interleave across features so that separating them would need hand-merged intermediate states, combine those features into one commit. Write each squashed commit a new message with the required trailers, keep the final tree byte-identical to the old tip, and check that every resulting commit builds. Keep fixes to pushed or released work as separate commits.
- Before pushing, make sure no unpushed commit message or file mentions a temporary branch or worktree. If a commit points a dependency at one, get that work onto the library's main branch first, then fold the change into the original commit.
- Before committing, run the project's configured formatter and linter on the code being committed, and run the project's configured tests relevant to the changes. Fix formatting, lint, and test failures within the requested scope, then verify all checks that ran pass on the final changes before committing.
- Skip checks whose configuration, tools, or tests are missing, and name the skipped checks when reporting the commit. If a check runs and fails, report the blocker and do not commit.
- Use concise Conventional Commit messages: `type(scope): summary` or `type: summary`.
- Mark breaking changes with `!` immediately before the colon: `type(scope)!: summary` or `type!: summary`.
- Put commit metadata in a final Git trailer block, separated from the subject or body by a blank line, with no prose after it. Order `Author` before `Linear-Issue` when both apply.
- For AI commits, add an `Author: <exact-model-id>` trailer. Use your exact model ID from the current prompt, including its version and variant. If the prompt omits the exact ID, ask the user for it before committing.
- When the committed work belongs to a known Linear issue, add a `Linear-Issue: <issue-id>` trailer, for example `Linear-Issue: RIV-374`. Use the hyphenated key so Git recognizes it as a trailer. Omit it when no issue applies; never invent an issue ID.
- Choose exactly one type from this alphabetized list:

| Type | Use for |
| --- | --- |
| `build` | Build system, compiler, packaging, or artifact changes |
| `ci` | Continuous integration and delivery configuration |
| `deps` | Dependency additions, removals, and version updates |
| `dev` | Local development tooling and developer workflows |
| `docs` | Prose and reference documentation changes |
| `example` | Code examples and sample project changes |
| `feat` | New user-facing or externally observable behavior |
| `fix` | Corrections to unintended behavior |
| `locale` | Localized strings and translation resource changes |
| `perf` | Measurable performance improvements without behavior changes |
| `refactor` | Internal restructuring without behavior changes |
| `test` | Test-only additions or corrections |

- Write the summary in lowercase imperative form, without a trailing period.
- Use the `ui` scope for user interface layout, styling, and presentation changes.
- Omit generic or redundant scopes such as `project`, `app`, or `code`.
