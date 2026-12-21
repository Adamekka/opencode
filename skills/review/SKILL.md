---
name: review
description: Review an entire project or a specific change, feature, or concern and fix verified findings. Use for explicit code reviews, final review of substantial application or library code changes, and every non-trivial fix, including standalone fixes. Do not invoke automatically for plans, reports, one-off visualizations, routine documentation, or other low-impact edits.
---

# Review

**Keep the same scope through every [review round](#review-rounds).** When leading a review, run GPT first, then Claude, then Gemini. After a fix that changes behavior, restart with the first selected reviewer on the updated work.

## Review scope

- **Scoped review.** Review the requested change, feature, diff, or specific concern. Trace callers and shared implementations only to assess that work and its effects. Never expand a scoped review into a project audit.
- **Standalone full-project review.** When the user requests the whole project, give every reviewer the entire project in every round, including after fixes. Continue until all required reviewers clear the same final version of the whole project.
- **Report-only assignments.** Return one report without editing or starting reviewers, even when the scope is an entire project. The caller decides what to do next.
- Batch fixes when useful. Explicitly include each non-trivial fix in scope, even across separate commits.
- Apply all relevant criteria from [Feature completeness](#feature-completeness) onward within scope. Behavior-preserving refactoring can qualify even when the code works.
- For Rivia paywalls and onboarding purchase steps, apply [rivia-paywall](../rivia-paywall/SKILL.md). Include the applicable offer states and available evidence in the reviewer brief. Flag missing verification separately from demonstrated defects.
- Fix verified, worthwhile findings directly within the authorized implementation scope. Recommend changes outside that authority. Ask only when a user decision is needed.

## Reviewers

### Who starts them

| Your role | Action |
| --- | --- |
| Top-level thread running the review | Start reviewers. Verify their findings without conducting another independent review yourself. |
| Assigned reviewer | Apply the criteria to the named scope in report-only mode. Use [Output](#output). Never edit, commit, or start reviewers. |
| Other delegated child or subagent | Review your work yourself using these criteria. The parent's review covers combined work. Never start reviewers. |
| Top-level thread without T3 tools or any offered reviewer | Review the work yourself and report why reviewers could not run. |

### Availability

Load the deferred T3 tools `delegate_task`, `orchestrator_capabilities`, and `task_cancel` together. Call `orchestrator_capabilities` once per thread. Check each exact combination.

| Reviewer | Provider | Model | Options |
| --- | --- | --- | --- |
| GPT | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Claude | `claudeAgent` | `claude-opus-5-6` | `effort: xhigh` |
| Gemini | `antigravity` | `gemini-4-neon` | `thought_level: xhigh` |

| Condition | How to proceed |
| --- | --- |
| User or invoking skill limits reviewers | Run only the requested subset. Report who ran by request. |
| Provider, model, or options unavailable | Run with the offered reviewers. Report missing Claude or GPT access. |
| Claude or GPT usage limit | Mark that review pending and start the next selected reviewer immediately. Gemini can run with either or both reviews pending. |
| Gemini unavailable | Finish without Gemini. |
| Gemini usage limit | Cancel the queued retry with `task_cancel` and finish without Gemini. Do not launch Gemini again in this thread before the reset time given in the error. |

Never substitute another provider, model, effort level, or native subagent.

### Review rounds

Start reviewers in **GPT → Claude → Gemini** order, one at a time unless [usage limits](#availability) defer a review. Each reviewer's pass counts as [one round](#running-a-round).

- **Clean round.** If the round needed no behavior fix, advance to the next selected reviewer who has yet to start on this version.
- **Known gaps.** Adding or updating a [known-gap entry](#low-value-findings) counts as the same version for review purposes. Keep completed passes and pending reviews. If the round also includes a behavior fix, restart for that fix.
- **Pending review.** Keep the T3 task ID and continue independent work. T3 automatically retries when usage returns, so do not launch a duplicate. Process the report like any other round, even if it arrives after Gemini.
- **Text-only fix.** A fix that changes only documentation, comments, or test names counts as the same version for review purposes. Check the new text against the finding and the code yourself. Keep completed passes and pending reviews, and count the round as that reviewer's pass. Text that changes what a program, user, or agent does counts as a behavior fix, such as UI strings, log names, and agent instructions.
- **Behavior fix.** Any other change to the reviewed work invalidates earlier passes, including in a round that also has text-only fixes. Cancel outstanding reviews of the old version with `task_cancel` before editing. Make and verify the fixes. Restart with the first selected reviewer on the original scope, even after a minor fix from Gemini.
- **Finish.** All selected reviewers must clear the same final version within the current scope, subject to [availability](#availability). A usage limit never waives a required Claude or GPT review.
- Treat prior rejections and recorded known gaps as resolved unless new evidence appears. Report disagreements.
- Pause and ask when a fix needs a user decision.
- A failed round or unusable reviewer summary makes the review incomplete unless a usage limit triggered the rules above.

### Running a round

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
5. **Resolve the round.** Fix worthwhile findings yourself without delegating. Record [low-value findings](#low-value-findings) as known gaps. Verify changes and follow [Review rounds](#review-rounds) on the same scope.
   - For a standalone full-project review, resolve one finding at a time. Verify and commit each fix or known-gap entry with [git-commit](../git-commit/SKILL.md) before moving to the next finding. Finish the round's findings before requesting another project-wide review.

### Verification recovery

- A failed check blocks the commit. Diagnose and fix in-scope failures. Rerun affected checks on the final changes within the same review.
- If a tool changed unrelated code, undo only changes attributable to your run. Narrow the tool's scope before retrying.
- Keep required checks intact. Pause for necessary decisions or approvals, then resume.
- If verification or a commit remains blocked after in-scope remedies, preserve unfinished work, report the blocker, and mark the review incomplete.

### Low-value findings

Weigh real-world likelihood and impact against effort, added code, and regression risk. Use the actual trigger, regardless of reviewer priority. Never invent numerical odds.

| Assessment | Action |
| --- | --- |
| Expected benefit justifies the cost | Fix within scope. Even rare data loss, security holes, or reachable crashes can qualify. |
| Expected benefit is too small | Record a known gap. Avoid guards, branches, and abstractions for implausible cases. |
| Previously recorded gap without new evidence | Treat it as resolved and continue with the other findings. |

For each low-value finding, follow [projects-docs](../projects-docs/SKILL.md).

- Under **Known gaps** in the feature doc, describe the edge case, outcome, and reason for leaving it unhandled.
- Update existing entries instead of duplicating them. Keep these notes out of code comments.
- Report a pass with only known gaps separately from a pass with no findings. Documenting a gap never triggers an extra [review round](#review-rounds).

## Feature completeness

1. Derive necessary actions from purpose, requirements, and established behavior. Look for actions missing from both code and tests.
2. Trace each action from UI or public API through persisted results where applicable.
   - For CRUD, check create, read, update, and delete individually.
   - For other workflows, check relevant cancellation and reversal paths.
3. Explain the impact of missing actions. Respect intentional limits and clarify uncertain requirements before assuming an operation is necessary.
4. When a missing feature leaves an important user need unmet for the product's purpose, label it a feature proposal and explain its benefit.

## What to look for

| Area | Check |
| --- | --- |
| Correctness, security, performance, tests | Identify concrete defects and risks left uncovered by tests. |
| Architecture and technical debt | Identify coupling, indirection, complexity, and maintenance costs. Recommend a better design with tradeoffs, including removal or a rewrite when warranted. |
| Shared behavior | Locate repeated formulas, behavior, or logic. Identify the shared responsibility and prefer existing implementations. Similar appearance alone cannot justify extraction. |
| Conventions | Cite the applicable instruction or established pattern and the conflicting implementation. |
| UI | Inspect rendered hierarchy, layout, readability, consistency, and controls when available. Separate observations from source-based concerns. |
| UX | Trace flow, discoverability, interaction feedback, loading and empty states, recovery, and avoidable friction. |
| Developer experience | Look for confusing or fragile APIs, diagnostics, configuration, builds, and tests. |
| Accessibility | Check keyboard access, focus, names, semantics, assistive technology, contrast, and text scaling. Explain which interaction excludes whom. Use [visual design](#visual-design) for contrast. |

### Migrations

- For Apple apps, use `asc` to identify the latest App Store and TestFlight builds. Trace their commits in Git to verify which formats shipped.
- Check fresh installs, skipped-release upgrades, and migration-chain dependencies before removing a migration.
- Remove migrations for never-shipped formats and completed migrations no supported upgrade needs. If safety is uncertain, keep the migration and report missing evidence.

### Production logging

- Each failure event needs the underlying error, failing phase or path, and non-identifying classifiers that distinguish causes without reproduction. Examples include URL scheme, HTTP status, and content-type category.
- Flag silent new failure paths and events combining unrelated causes under one name. Follow project logging rules and exclude user content and identifiers.
- Never alert or log errors for expected outcomes, including cancellation, user or organization restrictions, and deliberate app failures.

### Documentation

- Compare project docs and `AGENTS.md` with reviewed behavior, requirements, and workflows.
- Report missing, stale, contradictory, or duplicated guidance. Cite the passage and conflicting code or decision.
- Follow [projects-docs](../projects-docs/SKILL.md) for fixes. Describe only current agreed behavior.

## Visual design

Assume intentional native styling, primary through tertiary text hierarchy, accent-tinted controls and values, and dimmed disabled or locked states.

| Observation | Response |
| --- | --- |
| Clipping, overlap, truncation, or unreachable controls | Fix the broken layout directly. |
| Contrast or readability concern | Require evidence of difficulty, such as a ratio below the WCAG minimum on the real background. A brighter alternative proves nothing. |
| Verified readability problem | Preserve hierarchy. Prefer semantic styles or theme adjustments over turning secondary text, tints, and disabled states into primary text. |
| Restyling, including color, emphasis, icons, or replacing native controls with custom ones | Recommend the change. Obtain user approval before implementing. |

## Evidence and judgment

- Verify assumptions against implementation and requirements. Never invent findings to fill categories.
- Support each finding with location, impact, and an actionable recommendation. Maintenance cost, convention drift, friction, and accessibility barriers count without a reproducible bug.
- For bugs, describe the trigger and how ordinary it is. Flag contrived or extremely unlikely conditions as known-gap candidates.
- For refactoring, explain current cost, expected benefit, tradeoffs, and regression risk. Avoid personal taste and speculative future needs.
- Call out AI slop plainly when it creates defects or needless complexity. Name the defect and impact. Never infer authorship from style alone.
- State material inspection and verification limits, especially for UI, UX, and accessibility.

## Output

Group instances of the same underlying problem. Give each finding a unique sequential number starting at 1 in its heading or label.

| Per finding | Include |
| --- | --- |
| Classification | Category and impact-based priority. Explicitly distinguish refactoring suggestions from defects. |
| Evidence | File and line references or UI location, concrete impact, and applicable [evidence](#evidence-and-judgment). |
| Resolution | Implemented fix or remaining actionable recommendation. |
| Implementation difficulty | `Low`, `Medium`, or `High` based on scope, risk, dependencies, and verification effort. |

Include the review outcome.

- If you ran reviewers, report round count, fixes per round and who raised them, rejections with reasons, and reviewers who cleared the version after the last behavior fix. List text-only fixes made after a reviewer's pass.
- Explain missing reviewers, pending or skipped rounds, and incomplete reviews. If Gemini did not run, say so in one line with the reason and any reset time. List recorded gaps and their documents.
- Report the scope reviewers cleared, verification results, and remaining blockers. For standalone full-project reviews, include fix commits and whether the required reviewers cleared the whole project.
