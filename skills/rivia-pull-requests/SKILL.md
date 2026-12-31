---
name: rivia-pull-requests
description: Before you commit, push or hand over work in any RiviaCorp repository.
---

# Pull requests in RiviaCorp repositories

In every RiviaCorp repository, finished work goes into a pull request, and merging it is the user's approval. Never merge, and never push to `main`, `staging` or `prod`, unless the user asks for exactly that. Automation the user set up, such as dependency updates, may keep pushing by itself. Repositories outside RiviaCorp don't use this workflow.

[git-commit](../git-commit/SKILL.md) applies too. Where it says "pushed", read "merged". The limits on rewriting and undoing below replace its own. This workflow is also the permission to push your branch and open the pull request where another skill asks for one before a push.

## The branch

- Work on your own branch, started on GitHub's version of the branch it will be merged into: `staging` in a repository that has it, otherwise `main`. Independent pieces of work get a branch and a pull request each, and so does each repository.
- Before every push, read the commits that would go out. If one isn't part of this work, such as an unpublished commit of the user, take it out of your branch and leave the original where it is.
- You may rewrite your own branch until it's merged, also after you pushed it. Use `--force-with-lease=<branch>:<the hash you pushed last>`, because the bare option can overwrite a commit that somebody else added. Never rewrite another branch, or commits that another open pull request builds on. Fix or undo merged work only with a new commit or `git revert` in a new pull request, never with a force push.

## Checks

- The complete checks have to pass once on the final commit before the pull request is open. Until then, run only the ones your changes affect.
- In a server repository, the `pre-push` hook runs the complete tests on the machine you push from. That is this run, so don't start them yourself right before it.
- Don't repeat on another machine what passed, unless only that machine can check something. If something the checks need is missing, fix that first. Never open the pull request without them.

## The pull request

- Open it once the work is finished, checked and reviewed. If the user wants something solved differently, change the branch, check and review it again, and update the description.
- The user reads only the pull request, on a phone and in a few seconds, and not the thread it came from. Write at most five points of about ten words each, on what people notice, the most important first. No introduction and no explanations.
- Anything else the user must know gets its own short point too, such as something to do before merging, a server the merge restarts, something that got worse, or a check that failed or is missing. Never leave it only in your final message. Passed checks and reviews go without saying, because the pull request isn't open without them.
- Don't open a pull request that turns an automatic check into a step by hand. Build the check into CI first, as [rivia-apps](../rivia-apps/SKILL.md#ci-and-backend-versions) says.
- Everything else belongs in the commit messages. Leave out anything private when the repository is public.
- Put each picture directly below its own point, never all of them at the end: first the points with a picture, each as a bold line with the picture under it, then the others as bullets. At most two pictures, before and after side by side. Write `![what it shows](./name.png)` and upload with `gh pr edit <number> --body-file <file> --attach ./name.png`, because local files don't show on a phone. A picture holds at most two phone screens. When you change the description later, start from the one on GitHub, so that the uploaded links stay.
- A rebase merge gives commits new hashes. Pin CoreUtils or BackendUtils only to a commit on their `main`, after its pull request is merged. When pull requests depend on each other, say in each which one comes first.

## After the merge

- Merging into `staging` deploys there. To watch a deployment, use the hash that the commit got on `staging`, not the one on your branch. Production is a separate step that the user approves. Push the exact commit that runs on staging to `prod` as a fast-forward. Never merge into `prod` with a pull request, because its new hashes would make the branches drift apart.
- Remove your branch, and the worktree if you created it, once both are clean, unused and hold nothing that wasn't merged. Update the local `main` or `staging` when it's checked out, clean and unused by others: with `git pull --ff-only`, or with `git pull --rebase` when `git cherry` marks each of its own commits with `-`, which means they're copies of merged ones. Leave anything else alone and say so.
