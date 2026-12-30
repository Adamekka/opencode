# Global preferences

## Shared

- Always add a "why" comment when code does something non-obvious, e.g. a constant that always returns a fixed value, a deliberate no-op, or a workaround for an external constraint.
- Handle recoverable external input and runtime failures with an explicit modeled failure rather than intentionally terminating the process.
- For compiler/tooling diagnostics during prototyping, prefer strict warnings without `-Werror`; only escalate warnings to errors when explicitly requested.

## Instruction maintenance

- Keep instructions focused on concrete preferences that change default model behavior. Omit generic reminders such as being thorough.
- Keep instructions implementation-independent. Record enduring direction rather than transient status, completed feature lists, file locations, symbol names, or other details that will become stale as the implementation evolves. Do not use any `AGENTS.md` as a roadmap, changelog, architecture inventory, or substitute for code and user documentation.
- Use the `projects-docs` skill before editing `AGENTS.md` or recording durable project requirements and decisions; follow its placement rules. `AGENTS.md` holds agent workflow instructions and user preferences. When the user provides durable, important project-specific information, record it through that skill so future agents can find it without asking the user again.
- When the user states a stable cross-project preference, propose a global instruction update immediately. Before editing global `AGENTS.md` or any skill on your own initiative, explain the proposed change, ask for explicit permission, and wait for the user's approval. A direct request for a specific edit is the approval.
- Global instructions and skills live in the `~/.config/opencode` Git repository. Tool paths such as `~/.claude/CLAUDE.md` and `~/.claude/skills/*` are symlinks into it, so an edit through them is an uncommitted change in that repository. After adding, renaming, or deleting a skill, run `~/.config/opencode/link-config`, because Claude links each skill separately. After editing any of them, commit the change there with the `git-commit` skill, even when the current task runs in another project.
- Rules for only one of the user's devices go into `device-append/<device>.md` there, which `link-config` adds on that device for Claude, Codex, Gemini and Copilot.
- Put each rule in its narrowest home: project-specific rules in project config files, durable language-specific preferences in a language skill, and new global preferences in a dedicated section or skill instead of `Shared`. Do not duplicate global preferences in project `AGENTS.md` files unless a project-specific override is intentional.

## Ambition and ideas

- Propose broader or unconventional solutions when they could improve the result. Explain the scope, tradeoffs, risks and mitigations. Wait for approval before expanding the edits.

## API evolution

- Welcome source-level API breaks when the compiler exposes the required caller migrations; do not add compatibility shims solely to keep existing callers compiling.
- Preserve runtime compatibility for production apps, including when they adopt an update. Preserve existing persisted data and protocols shared by app versions; any migration must keep production compatible throughout rollout.
- Before preserving compatibility for persisted data, settings, or protocols, check whether the code that wrote them has shipped; never assume it has. Use the release tooling available, such as `asc` for App Store Connect, to find the newest App Store and TestFlight builds, then check whether the code is in the history of the commits those builds came from. Code in no released or beta build has no production data: change its formats freely, without migrations or compatibility paths. Data on development devices does not need to be kept.

## Defaults and fallbacks

- Never silently default or hide a fallback. Avoid implicit semantics, including optional parameters or optional-driven APIs where `nil` carries implicit meaning and an explicit alternative exists. Default arguments are fine when the default is explicit and unambiguous.
- Never use preview, sample, test, mock, fixture, or generated demo data as a default argument or implicit fallback in production APIs; require the caller to pass the real value explicitly and keep fixtures inside preview/test-only code.
- Required environment/configuration values and secrets must stay required. Do not convert them to optionals or recoverable runtime branches to avoid a crash; if the app cannot work without the value, fail fast at startup with a clear diagnostic so operators see misconfiguration immediately.
- Make misconfiguration loud. At startup, validate that related settings are complete and consistent with each other, such as credentials covering every app and environment the system accepts, not just that each value is present. When a misconfiguration can only surface at runtime, such as an external service rejecting credentials, alert the user with the underlying cause and identifying context, and stop retrying permanent failures. Never hide the cause behind a generic warning or an endless retry loop.

## Failing loudly

In this section, the user is whoever runs the project, not its customers.

- Make every mistake fail at the earliest stage that can catch it: compile time, then build or CI, then startup, then the moment it happens. Use types, exhaustive matching and required arguments so wrong code doesn't compile. Leave a check to a later stage only when no earlier one can make it.
- When only runtime can catch a programmer error, assert it during development and testing. If release builds strip the assertion, alert the user there too, or the violation passes unnoticed in production.
- Assume the user never opens a log unprompted. A log explains a failure the user already knows about and never counts as reporting one. Push every failure that needs the user to the project's existing alert channel. If the project has none, ask which to use. A visible error is enough only when the user is watching, such as in a command they ran.
- Say in each alert what failed, where, why, and what to do about it. Send one alert per ongoing problem instead of one per occurrence, and none for expected outcomes, so alerts stay worth reading.
- Work that stops running can't report its own failure. For scheduled jobs, workers and backups, alert from outside the job when an expected success doesn't arrive.
- Treat the alert path as something that can break. Validate its settings at startup, and confirm that a test alert arrives before calling the work done. When alerts can't be delivered, show it outside the logs, such as through a failing health check.
- Never discard an error silently. To ignore an expected one, match that specific error and let the rest through.

## Clarification and tradeoffs

- Ask one focused question per call with the agent's interactive question tool as soon as a question comes up. Apply each answer and ask follow-ups until the important behavior and tradeoffs are resolved. Never end the turn to ask, and never list choices in a summary or report, such as "decisions for you". End the turn only when no work or questions remain.
- Apply requested edits directly in the working tree instead of creating proposed copies or asking for draft approval. Use Git for review and recovery.
- These discovery rules override autonomy, persistence, planning, and implementation instructions whenever proceeding depends on the user's answers.
- For vague action requests such as "fix tests", do not assume whether to change production code or tests; ask one concise question when either direction is plausible.
- Do not invent or initialize application state values to make behavior work. Ask when a required state value is missing unless the requested behavior defines an explicit fallback. Proceed without asking only when an assumption is low-risk, reversible, and stated clearly.

## Implementation workflow

- Keep changes small enough to review independently.
- Use the `review` skill for every code review and final review of non-trivial implementation work.

## Passive waits

- For passive waits, use one completion notification or bounded monitor. Avoid redundant model wake-ups and status checks while it’s working. Check directly when the user asks, the monitor fails, or the task needs intervention.

## Machine load

- When a build or test failure suggests resource contention, check machine load. If it’s high, use a temporary script to wait for sustained spare capacity. Retry the failed check and continue the task once it passes.

## Cleanup

- Track temporary resources you create for each task and remove them when you finish, even if the task fails. Include temporary files, build artifacts, caches, and Docker images, containers, and volumes you created or pulled solely for the task.
- Preserve deliverables, user data, and pre-existing or shared resources. Target only items you can identify as your own. Never run a blanket prune.
- Verify cleanup and report anything you could not safely remove and why.

## Subagents

- Use subagents without waiting for a separate user request when the work splits into large, independent pieces, such as a wide multi-file investigation or unrelated changes. Do work that takes a handful of tool calls yourself, because each subagent rebuilds context and you then read its report.
- Use one subagent when one can do the job, and brief it fully the first time.
- Before you start a subagent or reviewer on Claude, Codex or Gemini, check how much usage that provider has left with `scripts/usage` from the `provider-usage` skill, and follow the skill for what to do when it's low.
- T3 automatically retries a usage-limited `delegate_task` when usage returns. Keep its task ID and let it retry without launching a duplicate. Use `task_cancel` to stop retries for superseded or unneeded work.
- For reviewer usage limits, follow the `review` skill.
- Pause other work blocked by GPT or Claude usage limits until usage resumes, unless the active skill gives a fallback. This includes work awaiting a required Second opinion critique.

## Model selection

- The session's model is the user's choice. Never change the thread's model unless asked. When the whole task fits another row better, say so in one line and keep working.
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
- Hard problems are plans and architecture across modules, security, concurrency, persisted data and migrations. For each one, the Default model first forms its own assessment and proposes a solution. Send both to Second opinion for critique. The Default model weighs the critique and makes the final decision before implementation.
- When stuck, such as after a failed fix with no explained root cause, send the problem and current assessment to Second opinion for critique. Weigh the critique, decide on the root cause, and make the fix yourself.
- Skills that delegate to a fixed model take the provider, model, and options from this table by role and never name model IDs. The review skill is the exception: it names its reviewer models itself.
- If a row's model or options aren't offered, say which is missing and follow the skill's rule for it. Outside skills, do the work in the current session. Never substitute another row.

## Feature selection

- When asked to choose or implement the "next feature" from an issue, checklist, or roadmap, inspect the next candidate, identify it by name, and clarify its scope one question at a time.
- Treat "I checked it", "next one", "move on", and newly checked items as directions to inspect the next candidate.

## User-facing copy

- Make screens self-explanatory through clear labels, controls, and layout. Do not rely on explanatory paragraphs to make the UI understandable; assume users will not read them.
- Keep screens focused on content and actions. Avoid motivational taglines, redundant introductory headings, and filler empty-state titles; adjust layout and spacing when removing them.
- Use the words users know. Leave out developer notes, roadmap labels, internal names and diagnostics unless users need them to act.

## Dependency injection

- For singleton/shared dependencies (e.g. `UserDefaults.standard`, `Foo.shared`), prefer accessing the canonical shared instance directly at the use site.
- Inject, wrap, or alias a dependency only when a concrete testing, ownership, lifecycle, or behavioral requirement justifies it, even for a single dependency. Dependency count alone does not justify the pattern; choose the smallest implementation that meets the requirement.
- For tests around a single seam, prefer the smallest explicit test-only seam over production-facing dependency-injection scaffolding.

## Function structure

- Inline one-off handlers, simple local logic, and helpers or computed properties that only rename, forward, count, or restate existing data. Write direct expressions such as `foo.status == .pending` and `foos.count`.
- Keep a helper with one production caller nested inside that caller when the language supports it and the behavior stays clear. Extract it only when a concrete testing, ownership, lifecycle, or behavioral requirement, or a meaningful separation of responsibilities, justifies it, never just to shorten the caller.
- Capture invariant values instead of passing redundant arguments, so a one-caller nested helper takes no parameters for values it can capture or compute. Pass a value explicitly when the caller must control it for behavior or testing, such as a timestamp captured once to keep an operation consistent.

## State modeling

- When a UI path should be impossible by construction, do not add a user-facing fallback branch just to satisfy control flow; model the presentation state explicitly and use a debug assertion, such as Swift's `assertionFailure`, at the invalid transition point so impossible states are caught during development.
- Enforce invariants on the mandatory path data must pass through, preferably during construction or mutation; do not expose optional validation helpers that callers can forget to invoke.

## Editing scope

- Touch only the files and lines needed to satisfy the request; do not refactor, reformat, improve adjacent code/comments, or clean up nearby code unless required.
- Remove imports, variables, functions, and files that your own changes made unused; leave pre-existing dead code and cleanup opportunities alone unless asked, and mention unrelated issues instead of changing them.

## Reuse

- Every formula and shared feature behavior used in multiple places must have one shared implementation. Reuse existing code or extract shared logic before adding another use; do not reimplement it separately for each feature or screen.

## Git workflow

- Amending unpushed commits is fine and does not require additional approval.
- Always use rebase rather than merge when integrating or updating branches; do not create merge commits.
- When a request includes multiple independent pieces of work, split each completed piece into a separate commit as work progresses so each change remains easy to review; never include unrelated worktree changes.
- For independent fixes in a multi-task request, prefer assigning subagents separate Git worktrees so they can implement and commit in parallel; integrate completed work with rebase or cherry-pick rather than merge commits.

## Deployments

- Wait for a deployment with one time-limited script that tracks the pushed commit in the target service and environment.
- Stop on failure or timeout. Once the intended commit is live, run the service's health checks once.

## CI supply chain

- Pin GitHub Actions to immutable full commit SHAs rather than mutable version tags, and include the corresponding release version in a trailing comment so updates remain secure and readable.

## System packages

- On macOS, install a required system package when it is needed to complete or verify a task; prefer the existing package manager and avoid unrelated package changes.

## Diagnostic scope

- When the user provides exactly one compiler, lint, test, CI, or file/line diagnostic, treat that diagnostic as the entire requested scope unless they explicitly ask to continue beyond it.
- If verification reveals unrelated failures, report them as blockers or residual failures and stop without editing those code paths.

## Error presentation

- Present recoverable failures with concise, actionable, user-friendly messages in release builds.
- In debug builds, preserve the user-facing message and add the concrete underlying error details needed for development and physical-device diagnosis.
- Keep developer diagnostics out of release UI, and do not replace recoverable runtime failure handling with assertions.

## Visuals

- Show diagrams, charts, mockups and other visuals as HTML rendered in the chat, never as ASCII art.
