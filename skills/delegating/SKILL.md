---
name: delegating
description: Before starting any subagent, delegate, reviewer or second opinion, and when stuck. Says which model does which work and with which options.
---

# Delegating

## Subagents

- Use one subagent when one can do the job, and brief it fully the first time.
- Before you start a subagent or reviewer on Claude, Codex or Gemini, check how much usage that provider has left with `scripts/usage` from [provider-usage](../provider-usage/SKILL.md), and follow it when usage is low.
- T3 automatically retries a usage-limited `delegate_task` when usage returns. Keep its task ID and let it retry without launching a duplicate. Use `task_cancel` to stop retries for superseded or unneeded work.
- For reviewer usage limits, follow [review](../review/SKILL.md).
- Pause other work blocked by GPT or Claude usage limits until usage resumes, unless the active skill gives a fallback. This includes work awaiting a required Second opinion critique.

## Model selection

- When the whole task fits another row better than the session's model, say so in one line and keep working.
- Use this table when delegating. Delegate the parts of a task that match another row. When your session already runs a row's model, do that row's work yourself.
- Pass the row's provider, model, and options explicitly on every delegate, including native subagents, because default efforts differ per model.

| Role | Work | Provider | Model | Options |
| --- | --- | --- | --- | --- |
| Default | Everyday coding, refactoring, tests, performance, translations, hard problems, and any delegate not listed below | `claudeAgent` | `claude-opus-5-6` | `effort: xhigh` |
| Writing | Docs, UI copy, and other prose people read | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Second opinion | Critique the assessment and proposed solution for hard problems and when stuck. Never solve the problem from scratch. Read-only advice, never code | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Reviewer | Code reviews and read-only audits | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |
| Computer use | Mouse and keyboard control of Mac apps | `codex` | `gpt-6.3-astra` | `reasoningEffort: xhigh` |

- Every model family solves problems in its own way and has its own blind spots, so a model from another provider finds what the first one misses. That's why Second opinion and Reviewer use a different provider than Default.
- Leave the Default row only for work another row names or when stuck. Task size alone is not a reason.
- For each hard problem, the Default model first forms its own assessment and proposes a solution. Send both to Second opinion for critique. The Default model weighs the critique and makes the final decision before implementation.
- When stuck, such as after a failed fix with no explained root cause, send the problem and current assessment to Second opinion for critique. Weigh the critique, decide on the root cause, and make the fix yourself.
- Skills that delegate to a fixed model take the provider, model, and options from this table by role and never name model IDs. Two skills are exceptions and name their models themselves: review, and [agent-instructions](../agent-instructions/SKILL.md) for updating other devices, where the newest version offered is right.
- If a row's model or options aren't offered, say which is missing and follow the rule for it in the skill you're working with. If that skill has none, do the work in the current session. Never substitute another row.
