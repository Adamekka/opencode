---
name: git-commit
description: When git.
---

# Git commit

- Rewriting commits is fine and needs no approval while only your own branch holds them and its pull request isn't merged, also after you pushed that branch. Push it with `--force-with-lease=<branch>:<the hash you pushed last>`, because the bare option can overwrite a commit that somebody else added. Never rewrite another branch without the user's explicit OK, and don't rewrite commits that another open pull request builds on. The rules below on amending, dropping and squashing apply only within these limits.
- Always use rebase rather than merge when integrating or updating branches; do not create merge commits.
- When a request includes multiple independent pieces of work, split each completed piece into a separate commit as work progresses so each change remains easy to review; never include unrelated worktree changes.
- For independent fixes in a multi-task request, prefer assigning subagents separate Git worktrees so they can implement and commit in parallel; integrate completed work with rebase or cherry-pick rather than merge commits.
- When committing fixes or refinements, whether the user requested them or a review found them, to a feature that is not yet merged, amend the original feature commit instead of creating a separate fix commit. To amend an earlier commit while preserving later work, commit with `git commit --fixup=<sha>` and run `GIT_SEQUENCE_EDITOR=true git rebase --autosquash <sha>~1`; agents cannot drive the editor an interactive rebase opens.
- To undo a commit that is not yet merged, drop it with `git rebase --onto <sha>~1 <sha>` instead of adding a commit that cancels it out, even when the user says "revert". Check the remote first. Undo a merged commit with `git revert` in a new pull request.
- When your branch already holds a feature followed by a trail of fix commits, squash it to one commit per feature before you open the pull request. Group each fix with the feature it fixes, using contiguous ranges so every resulting commit is a state the code was actually in; when fixes interleave across features so that separating them would need hand-merged intermediate states, combine those features into one commit of the same pull request. Write each squashed commit a new message with the required trailers, keep the final tree byte-identical to the old tip, and check that every resulting commit builds. Keep fixes to merged or released work as separate commits.
- Before you open a pull request, make sure none of its commit messages or files mentions a temporary branch or worktree. If a commit points a dependency at one, that library's pull request has to be merged first. Then fold the new pin into the original commit.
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

## Pull requests

- Work on your own branch, started on GitHub's version of the branch it will be merged into, which is `staging` in a repository that has it, otherwise the default branch. Once a piece of work is finished, checked and reviewed, push the branch and open its pull request. Independent pieces get a pull request each, and so does each repository.
- Before every push, read the commits that would go out. If one isn't part of this work, such as an unpublished commit of the user, take it out of your branch and leave the original where it is.
- Merging is the user's approval. If they want something solved differently, change the branch, check and review it again, and update the description. Automation the user set up, such as dependency updates, may keep pushing by itself.
- Write the description for the user, in plain words: what people notice, each as problem and solution, then what was checked on which machine with which result, then what to do before merging and what merging starts, such as a deployment. Leave out sections that would say nothing, and leave out anything private when the repository is public.
- Local pictures don't show on GitHub. Put them into your final message, and say in the description that they're there.
- The complete checks have to pass once on the final commit before the pull request is open. Until then, run only the ones your changes affect. A `pre-push` hook that runs the complete tests is that run, so don't start them yourself before it. Don't repeat on another machine what passed, unless only that machine can check something. If something they need is missing, fix that first. Never open the pull request without them.
- A rebase merge gives commits new hashes. Pin a library only to a commit on its default branch, after its pull request is merged. When pull requests depend on each other, say in each which one comes first.
- After the merge, remove your branch, and the worktree if you created it, once both are clean, unused and hold nothing that wasn't merged. If the local default branch is checked out, clean and unused by others, update it with `git pull --rebase`, which drops local copies of the merged commits. Leave anything else alone and say so.
