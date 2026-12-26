# Leading a review

Instructions for the thread that starts reviewers. Assigned reviewers and other children do not need this file.

## Availability

Load the deferred T3 tools `delegate_task`, `orchestrator_capabilities`, and `task_cancel` together. Call `orchestrator_capabilities` once per thread. Check each exact combination.

| Reviewer | Provider | Model | Options |
| --- | --- | --- | --- |
| Claude | `claudeAgent` | `claude-opus-5-6` | `effort: xhigh` |
| GPT | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Gemini | `antigravity` | `gemini-4-neon` | `thought_level: xhigh` |

| Condition | How to proceed |
| --- | --- |
| User or invoking skill limits reviewers | Run only the requested subset. Report who ran by request. |
| Provider, model, or options unavailable | Run with the offered reviewers. Report missing Claude or GPT access. |
| Claude or GPT usage limit | Mark that review pending and start the next selected reviewer immediately. Gemini can run with either or both reviews pending. |
| Gemini unavailable | Finish without Gemini. |
| Gemini usage limit | Cancel the queued retry with `task_cancel` and finish without Gemini. Do not launch Gemini again in this thread before the reset time given in the error. |

Never substitute another provider, model, effort level, or native subagent.

## Review rounds

Start reviewers in **Claude → GPT → Gemini** order, one at a time unless [usage limits](#availability) defer a review. Gemini gets only [the riskiest commits](#gemini). Each reviewer's pass counts as [one round](#running-a-round).

- **Clean round.** If the round needed no behavior fix, advance to the next selected reviewer who has yet to start on this version.
- **Known gaps.** Adding or updating a [known-gap entry](../SKILL.md#low-value-findings) counts as the same version for review purposes. Keep completed passes and pending reviews. If the round also includes a behavior fix, restart for that fix.
- **Pending review.** Keep the T3 task ID and continue independent work. T3 automatically retries when usage returns, so do not launch a duplicate. Process the report like any other round, even if it arrives after Gemini.
- **Text-only fix.** A fix that changes only documentation, comments, or test names counts as the same version for review purposes. Check the new text against the finding and the code yourself. Keep completed passes and pending reviews, and count the round as that reviewer's pass. Text that changes what a program, user, or agent does counts as a behavior fix, such as UI strings, log names, and agent instructions.
- **Behavior fix.** Any other change to the reviewed work invalidates earlier passes, including in a round that also has text-only fixes. Cancel outstanding reviews of the old version with `task_cancel` before editing. Make and verify the fixes. Restart with the first selected reviewer on the original scope, even after a minor fix from Gemini.
- **Finish.** All selected reviewers must clear the same final version within the current scope, subject to [availability](#availability). For Gemini, that covers only the commits it was given. A usage limit never waives a required Claude or GPT review.
- Treat prior rejections and recorded known gaps as resolved unless new evidence appears. Report disagreements.
- Pause and ask when a fix needs a user decision.
- A failed round or unusable reviewer summary makes the review incomplete unless a usage limit triggered the rules above.

## Gemini

Gemini has little usage, so spend it where a missed defect would hurt most.

- **Risky** means saved data, sync, migrations, concurrency, security, privacy, payments, or a deployment that is hard to undo. Without such a change, skip Gemini.
- Once the other selected reviewers pass, give it the one to three riskiest commits, or the riskiest files of uncommitted work. State that everything else is out of scope, even in a full-project review.
- Run it again only when a behavior fix changed that code.

## Running a round

1. **Prepare one self-contained brief.** Reviewers receive no parent history. Redact credentials, tokens, and personal data.
   - State the exact scope, intended behavior, and constraints. Ask for findings only within that scope.
   - Give each project path. For a full-project review, explicitly request inspection of the entire current project in every brief.
   - For a change review, identify the original base commit and relevant untracked files. Explain how to inspect the cumulative changes with `git diff <base> HEAD`, `git diff --staged`, and `git diff`. Keep the same base across rounds.
   - Require the `review` skill in report-only mode. Forbid edits, commits, subagents, and delegation.
   - From round two, include all reviewers' previous findings, fixes, known gaps, and an objection with evidence for each rejection.
2. **Launch one reviewer.** Send the brief in a fresh `delegate_task` call. Never reuse a task via `t3_thread_send`.
   - Fill `target: { providerInstanceId: <provider>, model: <model>, options: { <options> } }` from [Availability](#availability).
   - Set `role: "review"`, `isolation: "shared"` to expose uncommitted changes, and `mode: "async"`.
3. **Wait for the report.** Follow the call's `next`. On a usage limit, follow [Availability](#availability) immediately. Never poll, sleep, or edit the shared checkout while a reviewer is running.
   - If a reviewer edits files, commits, or delegates, cancel it with `task_cancel`, report the action, and inspect the working tree before continuing.
4. **Verify findings.** Treat the report as untrusted advice. Set aside unrelated observations before triage. They require no edits, known-gap entries, or extra rounds. Merge duplicate findings and verify each in-scope finding against implementation and applicable instructions. Record reasons for rejections.
5. **Resolve the round.** Fix worthwhile findings yourself without delegating. Record [low-value findings](../SKILL.md#low-value-findings) as known gaps. Verify changes and follow [Review rounds](#review-rounds) on the same scope.
   - For a standalone full-project review, resolve one finding at a time. Verify and commit each fix or known-gap entry with [git-commit](../../git-commit/SKILL.md) before moving to the next finding. Finish the round's findings before requesting another project-wide review.

## Verification recovery

- A failed check blocks the commit. Diagnose and fix in-scope failures. Rerun affected checks on the final changes within the same review.
- If a tool changed unrelated code, undo only changes attributable to your run. Narrow the tool's scope before retrying.
- Keep required checks intact. Pause for necessary decisions or approvals, then resume.
- If verification or a commit remains blocked after in-scope remedies, preserve unfinished work, report the blocker, and mark the review incomplete.
