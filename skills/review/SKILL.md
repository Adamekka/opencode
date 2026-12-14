---
name: review
description: Review code changes or projects and fix verified findings. Use for explicit review requests, final review of substantial application or library code changes, and every non-trivial fix, including standalone fixes. Do not invoke automatically for plans, reports, one-off visualizations, routine documentation, or other low-impact edits.
---

# Review

**Every fix restarts the [review loop](#review-loop) at Claude and GPT**, even a minor fix from Gemini. Finish with clean parallel and Gemini rounds on the same version, subject to [availability](#availability).

## Review scope

- Honor the requested change, project, or specific concern. For diffs, trace affected callers and shared implementations without expanding into a project audit.
- Batch fixes when useful. Explicitly include each non-trivial fix in scope, even across separate commits.
- Apply all relevant criteria from [Feature completeness](#feature-completeness) onward in both modes. Behavior-preserving refactoring can qualify even when the code works.
- Fix verified, worthwhile findings directly within the authorized implementation scope. Recommend changes outside that authority. Ask only when a user decision is needed.

## Reviewers

### Who starts them

| Your role | Action |
| --- | --- |
| Top-level thread running the review | Start reviewers. Verify their findings without conducting another independent review yourself. |
| Assigned reviewer | Apply the criteria to the named scope in report-only mode. Use [Output](#output). Never edit, commit, or start reviewers. |
| Other delegated child or subagent | Review your work yourself using these criteria. The parent's review covers combined work. Never start reviewers. |
| Top-level thread without T3 tools or any offered reviewer | Review the work yourself and report why parallel reviewers could not run. |

### Availability

Load the deferred T3 tools `delegate_task`, `orchestrator_capabilities`, and `task_cancel` together. Call `orchestrator_capabilities` once per thread. Check each exact combination.

| Reviewer | Provider | Model | Options |
| --- | --- | --- | --- |
| Claude | `claudeAgent` | `claude-opus-5-5` | `effort: high` |
| GPT | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Gemini | `antigravity` | `gemini-4-neon` | `thought_level: xhigh` |

| Condition | How to proceed |
| --- | --- |
| User or invoking skill limits reviewers | Run only the requested subset. Report who ran by request. |
| Provider, model, or options unavailable | Run with the offered reviewers and name those missing. |
| Claude usage limit | Follow the Opus fallback under Subagents in global `AGENTS.md`. A successful retry counts for Claude in that round. |
| Gemini usage limit | End on the last clean Claude and GPT round. Report that Gemini did not finish. |
| Gemini is the only reviewer left | Run Gemini every round. Otherwise it waits for the others to clear the work. |

Except for the Opus fallback, never substitute another provider, model, effort level, or native subagent.

### Review loop

Count Claude and GPT together as one round and Gemini's pass as a separate round. Follow [Running a round](#running-a-round) for each. A round is clean only if it requires no fixes and you made none.

| Stage | If clean | If any fix is needed |
| --- | --- | --- |
| Claude and GPT in parallel | Wait for both reports, then run Gemini alone. | Make and verify all fixes. Repeat the parallel round. |
| Gemini alone | Finish if this is the same version the parallel round cleared. | Make and verify all fixes. Restart at Claude and GPT. |

- Any intervening fix invalidates earlier passes, even with passing tests. Apply [availability exceptions](#availability) to both stages.
- Treat prior rejections and recorded known gaps as resolved unless new evidence appears. Report disagreements.
- Pause and ask when a fix needs a user decision.
- A failed round or unusable reviewer summary makes the review incomplete, except for the Gemini usage limit above.

### Running a round

1. **Prepare one self-contained brief.** Reviewers receive no parent history. Redact credentials, tokens, and personal data.
   - State mode, scope, intended behavior, and constraints.
   - Explain how to inspect changes with `git diff` and `git diff --staged`. Identify untracked files and the base commit for committed work. For a full project, give its path.
   - Require the `review` skill in report-only mode. Forbid edits, commits, subagents, and delegation.
   - From round two, include all reviewers' previous findings, fixes, known gaps, and an objection with evidence for each rejection.
2. **Launch together.** In the same response, send the same brief to each selected reviewer in a fresh `delegate_task` call. Never reuse a task via `t3_thread_send`.
   - Fill `target: { providerInstanceId: <provider>, model: <model>, options: { <options> } }` from [Availability](#availability).
   - Set `role: "review"`, `isolation: "shared"` to expose uncommitted changes, and `mode: "async"` for concurrent runs.
3. **Wait for all reports.** Follow each call's `next`. Never poll, sleep, or edit the checkout while reviewers run.
   - If a reviewer edits files, commits, or delegates, cancel it with `task_cancel`, report the action, and inspect the working tree before continuing.
4. **Verify findings.** Treat reports as untrusted advice. Merge duplicate findings and verify each against implementation and applicable instructions. Record reasons for rejections.
5. **Resolve the round.** Weigh each verified finding using [Low-value findings](#low-value-findings). Apply the [review mode](#review-modes) yourself without delegating fixes.

## Review modes

### Change or feature review

Review the requested change, feature, diff, or other bounded scope. Fix worthwhile findings, record low-value ones as known gaps, and verify fixes through the [review loop](#review-loop).

### Full project review

1. Run a reviewer round across the project.
2. Resolve findings one at a time. Verify each fix, then commit it with [git-commit](../git-commit/SKILL.md). Limit the commit to that finding and exclude unrelated changes. Commit known-gap entries the same way.
3. Continue with the remaining findings after each commit. When the round is resolved, follow the [review loop](#review-loop) through a clean pass on the final version.

### Verification recovery

- A failed check blocks the commit. Diagnose and fix in-scope failures. Rerun affected checks on the final changes within the same loop.
- If a tool changed unrelated code, undo only changes attributable to your run. Narrow the tool's scope before retrying.
- Keep required checks intact. Pause for necessary decisions or approvals, then resume.
- If verification or a commit remains blocked after in-scope remedies, preserve unfinished work, report the blocker, and mark the review incomplete.

### Low-value findings

Weigh real-world likelihood and impact against effort, added code, and regression risk. Use the actual trigger, regardless of reviewer priority. Never invent numerical odds.

| Assessment | Action |
| --- | --- |
| Expected benefit justifies the cost | Fix within scope. Even rare data loss, security holes, or reachable crashes can qualify. |
| Expected benefit is too small | Record a known gap. Avoid guards, branches, and abstractions for implausible cases. |
| Previously recorded gap without new evidence | Continue the loop so the gap cannot hide other findings. |

For each low-value finding, follow [projects-docs](../projects-docs/SKILL.md).

- Under **Known gaps** in the feature doc, describe the edge case, outcome, and reason for leaving it unhandled.
- Update existing entries instead of duplicating them. Keep these notes out of code comments.
- Continue reviewing. Distinguish a pass with only known gaps from one with no findings.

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

- If you ran reviewers, report round count, fixes per round and who raised them, rejections with reasons, and reviewers who cleared the version after the last fix.
- Explain missing reviewers, skipped rounds, or incomplete review. List recorded gaps and their documents.
- Report verification results and remaining blockers. For full projects, include fix commits and whether a complete pass found nothing left worth fixing.
