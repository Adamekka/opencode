---
name: review
description: Review an entire project or a specific change, feature, or concern and fix verified findings. Use for explicit code reviews, final review of substantial application or library code changes, and every non-trivial fix, including standalone fixes. Do not invoke automatically for plans, reports, one-off visualizations, routine documentation, or other low-impact edits.
---

# Review

**Keep the same scope through every [review round](references/leading.md#review-rounds).** When leading a review, run GPT first, then Claude, then Gemini. After a fix that changes behavior, restart with the first selected reviewer on the updated work.

## Review scope

- **Scoped review.** Review the requested change, feature, diff, or specific concern. Trace callers and shared implementations only to assess that work and its effects. Never expand a scoped review into a project audit.
- **Standalone full-project review.** When the user requests the whole project, give every reviewer the entire project in every round, including after fixes. Continue until all required reviewers clear the same final version of the whole project.
- **Report-only requests.** When the user or an assignment asks only to find, list or report problems, such as "only find bugs", review the work yourself. Return one report without editing or starting reviewers, even when the scope is an entire project. The user or caller decides what to do next.
- Batch fixes when useful. Explicitly include each non-trivial fix in scope, even across separate commits.
- Apply all relevant criteria from [Feature completeness](#feature-completeness) onward within scope. Behavior-preserving refactoring can qualify even when the code works.
- For Rivia paywalls and onboarding purchase steps, apply [rivia-paywall](../rivia-paywall/SKILL.md). Include the applicable offer states and available evidence in the reviewer brief. Flag missing verification separately from demonstrated defects.
- Fix verified, worthwhile findings directly within the authorized implementation scope. Recommend changes outside that authority. Ask only when a user decision is needed.

## Reviewers

### Who starts them

| Your role | Action |
| --- | --- |
| Top-level thread with a [report-only request](#review-scope) | Review the work yourself and return one report. Never start reviewers unless the user asks for them. |
| Top-level thread running the review | Follow [Leading a review](references/leading.md) to start reviewers. Verify their findings without conducting another independent review yourself. |
| Assigned reviewer | Apply the criteria to the named scope in report-only mode. Use [Output](#output). Never edit, commit, or start reviewers. |
| Other delegated child or subagent | Review your work yourself using these criteria. The parent's review covers combined work. Never start reviewers. |
| Top-level thread without T3 tools or any offered reviewer | Review the work yourself and report why reviewers could not run. |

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
- Report a pass with only known gaps separately from a pass with no findings. Documenting a gap never triggers an extra [review round](references/leading.md#review-rounds).

## Feature completeness

1. Derive necessary actions from purpose, requirements, and established behavior. Look for actions missing from both code and tests.
2. Trace each action from UI or public API through persisted results where applicable.
   - For CRUD, check create, read, update, and delete individually.
   - For other workflows, check relevant cancellation and reversal paths.
3. Explain the impact of missing actions. Respect intentional limits and clarify uncertain requirements before assuming an operation is necessary.
4. When a missing feature leaves an important user need unmet for the product's purpose, label it a feature proposal and explain its benefit.

## Simpler problem

Question the problem as well as its solution. When a narrower or reframed problem would still meet the user's need and has a much simpler solution, propose it.

1. Find the requirement, edge case, or assumption that causes most of the complexity. Check whether the user's need depends on it.
2. Describe the simpler problem and its solution, the code it removes, and the behavior or flexibility it gives up.
3. Label it a simplification proposal. The top-level thread asks the user before changing any requirement or behavior, and before fixing findings in code the proposal would remove.

When the simpler solution keeps all required behavior, report it as a refactoring finding instead.

## What to look for

| Area | Check |
| --- | --- |
| Correctness, security, performance, tests | Identify concrete defects and risks left uncovered by tests. |
| Failure detection | Find runtime checks that the compiler, build, CI or startup could make instead. Find failures that need the user but only reach a log, and background work that can stop without an alert. |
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
