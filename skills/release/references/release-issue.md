# Linear release issue

Keep Linear release issues focused on versions, user-visible changes, and tests. People look, they don't read: few words, and a picture or video for each test. Use only the parts below, and the [release block](#block-a-build) when a build needs it.

Keep source-verification details, authentication/profile/key/account identifiers, local paths and commands, Git hashes, dependency revisions, automated check results or waivers, legal-workflow decisions, authorization details, and reviewer commentary out of issue descriptions, comments, and attachments. Report relevant preparation results to the user in conversation instead. Do not add a `Release scope and checks` section or equivalent.

The issue title is exactly the following, with `❌ ` in front only while the target has a [release block](#block-a-build):

```text
version (build) - short description since first-included-version (first-included-build)
```

Use the target on the left and the first included release after the review baseline on the right. Include the version and build on both sides, even when the earlier issue was canceled. Use the target on both sides if it is the only included release.

```markdown
Builds 23 and 24, since 1.11.0 (22)

## What's new

**New**

* 🔴 **File imports** - Continue where they stopped

**Better**

* 🟡 **Prices** - Easier to find and compare

**Fixed**

* ⚪ **Long file names** - No longer overlap the size

## To test

### 🔴 First

- [ ] **File imports** · 23

Leave the folder during an import and come back to check that it continues.

[file-imports.mp4](https://uploads.linear.app/…)

### 🟡 Then

- [ ] **Prices** · 24

Needs an account that can still start a trial.

![Both plans with their prices](https://uploads.linear.app/…)

### ⚪ If there's time

- [ ] **Long file names** · 24

The name ends before the size and doesn't cover it.

![A long file name in the list](https://uploads.linear.app/…)
```

## First line

Name the included builds and the last version submitted to App Store Review, which is the baseline. Without a prior submission, write `never submitted to App Store Review` instead of `since …`. Write the full versions when the included builds have different ones, such as `1.12.0 (23) and 1.12.1 (24)`. For a build that isn't intended for production, add ` · TestFlight only`.

## What's new

- Group the changes as **New**, **Better** and **Fixed**, and leave out an empty group.
- Start each line with its priority and the feature's name in bold, as the app labels it. After ` - ` follow at most about eight plain words on what people get from it. The tests use the same names.
- One feature per line, about ten lines in all. Combine changes to the same feature, and describe the final behavior when a later build changed an earlier one.
- Put the most important ones first. A new feature that customers would get the app for is 🔴, even if it's a small tool or little code. It gets its own line and its own test.

| Priority | Heading under `To test` | Use for |
| --- | --- | --- |
| 🔴 | First | New features customers would get the app for, and changes that could break what the app is mainly for, lose data, affect a purchase or expose private information |
| 🟡 | Then | What people notice in normal use |
| ⚪ | If there's time | Small or rare things |

- Do not turn formatting, documentation, or test-only commits into product features or claim unperformed tests passed.

## To test

- Sort the tests under the three priorities. A test has the priority of its change. Leave out an empty heading.
- **Each test is a checkbox** with the feature's name in bold, ` · ` and the build that changed it. When a later build changes the feature again, it gets a checkbox of its own.
- Below it follows one sentence of at most about 15 words, with the setup, the step or the expected result that the picture or video can't show. Use the app's labels for controls and screens.
- Below that follows the picture or video. Keep both outside the list item, as in the example.
- Aim for about 15 tests. A 🔴 feature never shares a checkbox with another feature. Combine 🟡 or ⚪ features that can be tested on the same screen or in one run and have the same priority and build, and name each one in the checkbox as in What's new. Features that an earlier included build changed and nobody has tested yet stay in the list. Only the less important ones may share one checkbox under ⚪. Include features affected by dependency or internal changes when the history establishes that impact. Name individual games or challenges when they need separate testing.
- Verify the expected result against the corresponding release snapshot or its requirements. If it's still unclear, raise it in chat. Before saving, read the list as a tester and make sure each test can be followed without guessing what should happen.
- Convert an issue in an older format when you prepare its next build. Keep the checkbox state of every feature and build, and don't touch other issues only for their format.

Report added, removed and changed checkboxes in chat, separately from changed texts and pictures.

## Show each test

- **Video** for anything with more than one step, **picture** for how a screen looks.
- Record the release snapshot in a simulator or the running Mac app, in English and with made-up data. Never show data of customers or the user.
- Make a picture about 480 pixels wide. Circle in red where to tap or look, with numbers when the order matters.
- Keep a video under 20 seconds, without sound, as an H.264 MP4 with visible taps. End it on the result that counts as a pass and hold that for two seconds.
- When only a real device can do the step, such as a phone call or sync between two devices, show the screen where it starts, with what to set or tap circled, and write the expected result in the sentence. Add at most two short lines for what the picture can't show. Don't replace the picture with numbered steps.
- When the result can't be seen, show the screen where the test starts. No test is text only.
- When a later build changes the screen, replace its picture or video.
- While recording, stop at the first tap that fails, because the next ones land on another screen.

Upload and place the files as [Write text in Linear](../../linear/SKILL.md#write-text-in-linear) describes.

## Preserve verified feature tests

- Always use the latest prepared release before the target as the testing baseline for previously checked features, separately from the App Store Review history used for cumulative notes. For a new release, use the latest local release marker recorded before creating the target marker. For a resumed release, use the marker immediately before the target marker, not the target itself. Treat existing checked tests as verified through that baseline; do not ask the user to confirm it. Earlier changes already covered by that testing do not invalidate its results.
- Compare code and resolved dependency changes after that testing baseline with the exact target snapshot. When the target changes a feature, add a checkbox for the target's build, unchecked. Uncheck a completed earlier test only when a concrete change to its feature's behavior, layout, accessible interaction, or affected shared logic invalidates one of its tested expectations and verified testing does not already cover that change. A changed file, dependency revision, or inclusion in cumulative notes is not sufficient by itself; identify which tested expectation no longer applies.
- Translation or copy changes alone belong under localization testing, not a reset of every screen's functional checks. Reopen a feature's tests only when the text change specifically affects its operation, tested layout, or accessible interaction. Formatting, documentation, test-only changes, and version/build metadata do not invalidate functional test results.
- Keep unaffected tests checked and existing unchecked tests unchecked when they remain in scope. Remove tests that only cover changes through the review baseline. Merge overlapping tests of the same feature.

## Block a build

A build that must never be released gets `❌ ` at the start of its release issue's title, and this box at the top of its description:

```markdown
> [!CAUTION]
> **Do not release 1.12.0 (24).** Later builds no longer support the import history it saves. Release the next build instead.
```

- Name the exact version and build, and say in plain words what later builds no longer support.
- Before you add them, check in App Store Connect that the build isn't released or submitted for review. If it is, change nothing and tell the user.
- Change nothing else in the issue. Its status stays, so testing can go on.
- Never submit a build with this mark or box.
- The block is resolved when the next build becomes the issue's target. Remove `❌ ` and the whole box in that same edit, before you show the issue for approval. Never wait for the upload.
