---
name: agent-instructions
description: Before proposing or making a change to agent instructions, such as a global or project AGENTS.md, CLAUDE.md or a skill.
---

# Agent instructions

- Keep instructions focused on concrete preferences that change default model behavior. Omit generic reminders such as being thorough.
- Keep instructions implementation-independent. Record enduring direction rather than transient status, completed feature lists, file locations, symbol names, or other details that will become stale as the implementation evolves. Do not use any `AGENTS.md` as a roadmap, changelog, architecture inventory, or substitute for code and user documentation.
- Load [projects-docs](../projects-docs/SKILL.md) before editing any `AGENTS.md` or recording durable project requirements and decisions, and follow its placement rules. `AGENTS.md` holds agent workflow instructions and user preferences.
- Before editing global `AGENTS.md` or any skill on your own initiative, explain the proposed change, ask for explicit permission, and wait for the user's approval. A direct request for a specific edit is the approval.
- Global instructions and skills live in the `~/.config/opencode` Git repository. Tool paths such as `~/.claude/CLAUDE.md` and `~/.claude/skills/*` are symlinks into it, so an edit through them changes the rules of every running agent at once. Make changes in a separate worktree of that repository instead, and open a pull request with the `git-commit` skill, even when the current task runs in another project. The repository is public.
- Once the user merged it, update all their devices, so every agent follows the same rules: `git -C ~/.config/opencode pull --ff-only && ~/.config/opencode/link-config`, with `main` checked out, here and on the others, such as the NixOS PC, through `delegate_task` with that device's `environmentId`. `link-config` is needed because Claude links each skill separately. If a device doesn't answer, say in one line that it still has the old rules.
- Rules for only one of the user's devices go into `device-append/<device>.md` there, which `link-config` adds on that device for Claude, Codex, Gemini and Copilot.
- Put each rule in its narrowest home: project-specific rules in project config files, durable language-specific preferences in a language skill, and new global preferences in a dedicated section or skill instead of `Shared`. Do not duplicate global preferences in project `AGENTS.md` files unless a project-specific override is intentional.
- `AGENTS.md` is in the context of every task. Keep there only what matters in most tasks, plus the line that makes an agent load a skill. Move rules for a certain kind of work into the skill for it.
