# Loop thread brief

You are executing one burn-tokens loop in a new top-level T3 thread. Work only in the assigned target's repositories and loop mode. The coordinator supplies the target, loop mode (review or feature), invocation ID, its thread ID, current limits, prior results, and the resolved skill paths. Read the supplied burn-tokens skill for target eligibility, pairing, and repository availability and claim rules, but do not invoke its coordinator workflow, create another loop thread, or schedule future work.

## Before work

- For a feature loop, confirm that the target allows features and that this invocation's full-project review result qualifies it under the skill's rules. If either check fails, report the mismatch and stop before repository work.
- Repeat the burn-tokens repository availability checks and acquire its claim on every repository of the target before inspecting implementation files. If unavailable, report the reason and finish without doing repository work.
- Read the repository's applicable `AGENTS.md`, relevant product documentation, and required language and workflow skills. Use [projects-docs](../../projects-docs/SKILL.md) for project documentation.
- Establish the existing build and verification commands. Record the starting commit and clean status. A failed required baseline check blocks work in that area; report it rather than repairing unrelated paths.
- State the chosen feature or review scope and an implementation plan before non-trivial implementation.

## Review mode

Use [review](../../review/SKILL.md) in full-project mode. For the AITranscribe target, review both AITranscribe and AITranscribeBackend, including their shared API contract. Follow its review, fix, verify, commit, and resume loop until its stopping rule applies, a real blocker occurs, or the supplied limit is reached. Leave feature proposals for a later feature loop.

## Feature mode

Choose one useful feature within the assigned app's established purpose. Prefer documented requests and concrete gaps in existing user workflows. Describe its user benefit, expected behavior, and a bounded implementation. Avoid speculative integrations or new paid services without authorization.

Complete the real user workflow, including relevant persistence, cancellation, error recovery, accessibility, and localization. Verify behavior with the project's checks and inspect rendered UI when the work requires it. Before touching a simulator or emulator, use [simlock](../../simlock/SKILL.md) and the available T3 device workflow.

Use [review](../../review/SKILL.md) for the final feature review. Fix verified findings and recheck affected behavior. Commit with [git-commit](../../git-commit/SKILL.md), keeping the feature and its fixes together according to that skill.

## Finish

- Recheck ownership before changes, verification, and commits. Stop if competing activity appears. Do not touch a busy dependency or consuming app to finish a cross-repository change; report the dependency or choose a different self-contained task.
- Preserve unrelated files and existing external configuration. Do not push, deploy, publish, change production services, or edit global instructions or skills under this loop's authorization.
- On a required decision, failed verification, lost ownership, or the supplied deadline, stop the affected loop. Preserve unfinished changes and report their exact status. Do not commit a failed or unverified fix. The coordinator may already have ended, so this thread enforces its own deadline.
- Keep the claim while waiting for a user answer. The user answers in this thread.
- Release only this loop's repository claims after repository work and any child work have stopped. Finish with the feature or findings addressed, commit hashes, checks and outcomes, remaining changes, and deferred findings and decisions. State whether a complete review pass found nothing left worth fixing. Distinguish known gaps from an incomplete or unverified pass. Do not start the next loop.
