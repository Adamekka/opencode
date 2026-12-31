# Verify dependencies are current

This is a read-only release prerequisite. Check every dependency of the app and of the services it uses, including dependencies of dependencies. Resolve them in temporary clones so no real checkout changes, and run independent clones in parallel.

| Repository | Check when | Snapshot |
| --- | --- | --- |
| The app | Always | The target snapshot, with any pending manifest and lockfile changes that belong to the release |
| `<AppName>Backend` | The app has its own backend | `prod` on `origin` for a production target, otherwise `staging` |
| AppPlatform | The app uses CoreUtils | Same as the app's backend |
| BackendUtils | Either backend is checked | `main` on `origin` |

Confirm backend branches as described in [backend promotion](backend-promotion.md). For a resumed release, check the app at its recorded release snapshot.

## Swift packages

Update each lockfile in its clone and compare it with the committed one.

- **Backends and BackendUtils.** Skip `--dry-run`, because in a fresh clone it lists unchanged packages as additions.

  ```sh
  git clone --branch "<branch>" "<origin-url>" "<temporary-directory>/<repository>"
  swift package --package-path "<temporary-directory>/<repository>" update
  git -C "<temporary-directory>/<repository>" diff -- Package.resolved
  ```

- **Xcode apps.** Remove the lockfile from the clone first, because Xcode otherwise keeps the committed versions.

  ```sh
  git clone "<app-checkout>" "<temporary-directory>/<AppName>"
  cd "<temporary-directory>/<AppName>" && git checkout --detach "<target-commit>"
  rm "<path-to-Package.resolved>"
  xcodebuild -resolvePackageDependencies -project "<AppName>.xcodeproj" -clonedSourcePackagesDirPath "<temporary-directory>/packages"
  git diff -- "<path-to-Package.resolved>"
  ```

SwiftPM caches repositories, so confirm that the new CoreUtils and BackendUtils revisions match `git ls-remote "<repository-url>" "refs/heads/<configured-branch>"`. Local HEAD and remote-tracking refs do not prove freshness.

## Backend images and tools

RiviaCorp/ci sets the container images and Railway tools of the backends and BackendUtils. Apply its latest versions to the same clones. Each clone's directory must have its repository's name.

```sh
git clone "<ci-origin-url>" "<temporary-directory>/ci"
uv run --no-project --with pyyaml "<temporary-directory>/ci/ci.py" apply "<temporary-directory>/<repository>"
git -C "<temporary-directory>/<repository>" diff --stat -- . ':!Package.resolved'
```

## Everything else

When a repository commits a vendored copy, run its own sync script in the clone against a fresh clone of the source. BackendUtils copies the usage reporting contract this way. Any change means that the copy is outdated.

```sh
git clone "<contracts-origin-url>" "<temporary-directory>/usage-reporting-contracts"
cd "<temporary-directory>/BackendUtils" && python3 scripts/sync-usage-contract.py --source "<temporary-directory>/usage-reporting-contracts"
git diff --stat -- vendor
```

Check dependencies from any other package manager with that manager's own command for listing outdated packages.

## Result

- **Outdated.** An existing dependency moved to a newer version or revision, or the shared images, tools or a vendored copy changed. Packages that the update only adds or removes are a side effect.
- **Unverifiable.** A repository, branch or version could not be resolved. Report the error. A branch deleted upstream belongs here.
- **Newer version outside the declared requirement.** Report it, including open Dependabot pull requests for major versions. It does not block.

Report every outdated or unverifiable dependency as a blocker with its repository, current version and available version. When `prod` is outdated, say whether `staging` already has the update and only needs promotion. Then ask the user how to proceed and wait before version changes, commits, archiving, uploading, or Linear writes. Never update a dependency, start an update workflow, push, or promote a branch without the user's answer.

- **The user wants the updates.** Update BackendUtils first, then AppPlatform and the app's backend, because the backends take their shared versions from BackendUtils. Use each repository's `Dependency update` workflow, which tests the updates and pushes them to `main` or `staging`. Promotion to `prod` needs its own approval. Commit app updates separately from the release marker. Run this check again afterwards.
- **The user accepts them as they are.** Continue with only the listed dependencies and only for this target. Name them in the preflight report.
