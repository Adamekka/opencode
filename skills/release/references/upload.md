# Upload the build

Archive exactly the marker commit and upload it once, after the user approved its release issue. Testers, export compliance, and everything after the upload stay with the user.

## Before archiving

- Fetch, and find the marker commit on the default branch on `origin`. A rebase merge gives it a new hash, and commits merged in between can change what it contains. Compare its files with the snapshot you reviewed (`git diff <reviewed> <merged>`). If they differ, repeat the affected checks, review and notes for the merged commit. Use its hash from here on.
- `HEAD` has to be that commit, with no uncommitted changes. If the checkout is on something else or in use, archive from a temporary worktree.
- If your notes have the [upload's receipt](#upload), upload nothing, even when no list shows the build yet. Continue with `asc builds wait` and [Verify](#verify).
- Otherwise look for the build number in [both lists](#both-lists). If it's in neither, go on. If it's there, export and upload nothing, report it and ask. Only the empty record that your notes name as [your own export's reservation](#export) doesn't count.

### Both lists

A fresh upload shows only in the second list.

```sh
asc --read-only builds list --app "<app-id>" --platform "<IOS|MAC_OS>" --version "<version>" --build-number "<build>" \
  --processing-state all --paginate --output json
asc --read-only builds uploads list --app "<app-id>" --platform "<IOS|MAC_OS>" --cf-bundle-short-version "<version>" \
  --cf-bundle-version "<build>" --paginate --output json
```

## Archive

```sh
asc xcode archive --project "<AppName>.xcodeproj" --scheme "<AppName>" --configuration Release \
  --destination "generic/platform=<iOS|macOS>" --source-provenance \
  --archive-path "$HOME/Library/Developer/Xcode/Archives/<yyyy-mm-dd>/<AppName> <version> (<build>).xcarchive" \
  --xcodebuild-flag=-allowProvisioningUpdates --xcodebuild-flag=-disableAutomaticPackageResolution
```

- The second flag builds with the packages in the committed `Package.resolved`. Check that the file is unchanged afterwards.
- The output has to name the marker commit without uncommitted changes.
- Keep the archive. In this folder Xcode's Organizer lists it, and crash reports need its symbols. When you try again, use an existing archive only if its output named the marker commit. Otherwise archive to a new name.

## Export

Export only after the user approved the release issue. Sign with the account in Xcode and export to a file first, so that you can check what Apple gets.

```sh
asc xcode export-options generate --archive-path "<archive>" --output-path "<temporary-directory>/ExportOptions.plist"
plutil -replace manageAppVersionAndBuildNumber -bool NO "<temporary-directory>/ExportOptions.plist"
plutil -replace testFlightInternalTestingOnly -bool <YES|NO> "<temporary-directory>/ExportOptions.plist"
plutil -p "<temporary-directory>/ExportOptions.plist"
asc xcode export --archive-path "<archive>" --export-options "<temporary-directory>/ExportOptions.plist" \
  --ipa-path "<temporary-directory>/<AppName>.ipa" --xcodebuild-flag=-allowProvisioningUpdates
```

- For a Mac app, use `--pkg-path` with a `.pkg` file instead of `--ipa-path`.
- Without the first `plutil` line, Xcode may raise the build number, and the marker and Linear would name a build that doesn't exist.
- `testFlightInternalTestingOnly` is `YES` for every build that isn't intended for production. Apple then refuses it for the App Store and for external testers, and nobody can change that later. If the app has an external tester group, tell the user before you export.
- Export only when the last `plutil` line shows both values as intended. Export again when you resume, instead of using a file whose options you can't prove.
- The export can reserve the build number at Apple, as an upload in the state `AWAITING_UPLOAD` without a file. It belongs to this export if its ID is in `ContentDelivery.log` in the newest `<AppName>_….xcdistributionlogs` folder in `$TMPDIR`. Write its ID down, leave it there and go on. The upload with the file gets a record of its own.
- Check the bundle identifier, version and build of the app and of every extension and Watch app inside the exported file. All versions and builds have to match the marker.

## Upload

Right before the upload, read [both lists](#both-lists) once more, and check again that the issue is still [approved and has no release block](../SKILL.md#get-the-issue-approved).

```sh
asc builds upload --app "<app-id>" --ipa "<temporary-directory>/<AppName>.ipa"
asc builds wait --app "<app-id>" --platform "<IOS|MAC_OS>" --version "<version>" --build-number "<build>" --fail-on-invalid
```

- For a Mac app, replace `--ipa` with `--pkg "<temporary-directory>/<AppName>.pkg" --version "<version>" --build-number "<build>"`.
- Write down the upload's receipt together with the marker's hash before you wait. When you resume, wait for that upload instead of sending the file again.
- Both commands print nothing for minutes. A file of 170 MB took five minutes to upload and four more to process, so don't take that for a hang. Until `asc builds wait` finds the build, "is not available yet" is normal.
- Never add `--test-notes`, `--dry-run` or `--reserve-only`, because they write to App Store Connect too. Never use `asc publish`, because it also changes testers or submits the app.

## Verify

- Read the build back with the first of [both lists](#both-lists) and `--include preReleaseVersion,buildBetaDetail`. The upload counts only when its version, build and platform match the marker and `processingState` is `VALID`. `buildAudienceType` has to be `INTERNAL_ONLY` for a build that isn't intended for production, and `APP_STORE_ELIGIBLE` for one that is. Testers can install it when `internalBuildState` is `IN_BETA_TESTING`.
- Check that all three testers of the team are in the build's internal groups. If one is missing, keep the issue on `In Progress` and tell the user, who changes testers in App Store Connect. An invitation that isn't accepted yet doesn't block, but name it.

  ```sh
  asc --read-only testflight groups list --build-id "<build-id>" --internal --output json
  asc --read-only testflight groups testers list --group-id "<group-id>" --paginate --output json
  ```

- Report the state for TestFlight. If export compliance is missing, say that the user has to answer it in App Store Connect before anyone can install the build.
- After an uncertain or refused upload, read [both lists](#both-lists) before you try again. Never raise the build number to get past an error.
- Delete the exported file, the temporary folder, and a worktree you created for this. Leave the user's checkout alone.
