# Verify the backend is promoted to production

This is a read-only release prerequisite for apps with a backend repository named `<AppName>Backend`, usually the sibling `../<AppName>Backend`. Confirm the app's repository instructions or documentation identify it as the app's backend. If the app has no such backend, report `Not applicable`.

- Read the backend's repository instructions and deployment documentation to confirm its branches. Rivia backends deploy the `staging` branch to the staging environment and the `prod` branch to production. If the backend uses other branches or has no production branch yet, report what you found and ask.
- Confirm that `origin` is the backend's GitHub repository, then fetch both branches so the comparison uses the remote state rather than local or cached refs:

  ```sh
  git -C "../<AppName>Backend" fetch origin staging prod
  git -C "../<AppName>Backend" diff --stat origin/prod origin/staging
  git -C "../<AppName>Backend" log --oneline --no-merges --cherry-pick --right-only origin/prod...origin/staging
  git -C "../<AppName>Backend" log --oneline --no-merges --cherry-pick --left-only origin/prod...origin/staging
  ```

- `prod` can receive staging work as cherry-picked copies with different hashes, so a plain `origin/prod..origin/staging` range overstates what is missing. The `--cherry-pick` logs hide commits whose patch already exists on the other branch. A copy whose patch changed while resolving a conflict still appears, so inspect a listed commit's diff against `prod` before calling it missing.
- Report `Promoted` when the tree diff is empty or every listed staging commit is already in `prod` in content. Report `Not promoted` with each staging commit missing from `prod`, and `Diverged` with the commits on each side when `prod` also has changes missing from `staging`. Report `Unverifiable` when the repository, branches, or remote access cannot be established. Local commits that have not been pushed to `staging` are outside this check; mention them when present.
- A push to `prod` does not prove production runs it. When the Railway CLI is linked to the backend, compare the active production deployment's commit with `origin/prod` and report any mismatch. Report this deployment check as unavailable when access is missing; it does not block the release on its own.
- For a target intended for production, stop before version changes, commits, archiving, uploading, or Linear writes when the result is `Not promoted`, `Diverged`, or `Unverifiable`, unless the user confirms the target build does not depend on the missing backend commits. For a target explicitly not intended for production, report the result without blocking, because those builds use the staging backend.
- Do not push, merge, rebase, or deploy either branch as part of this check. Promoting staging to production requires a separate user request.
