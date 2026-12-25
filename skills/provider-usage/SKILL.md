---
name: provider-usage
description: Check Claude, Codex and Gemini usage before starting subagents.
---

# Provider usage

Run [scripts/usage](scripts/usage) by its full path in this skill's folder. It asks each provider's own command, costs no usage and takes about 10 seconds:

```sh
scripts/usage                # all providers
scripts/usage codex gemini   # only these
scripts/usage --json
```

It prints how much of each limit is used and when it resets. A provider can have several limits, and the fullest one decides.

Check once before a subagent or a batch of them, not before each one. Never poll.

| Result | What to do |
| --- | --- |
| Usage left | Start it. |
| 90% or more used | Start only what the task needs, and fewer at once. Leave optional work until the reset. |
| 100% used | Start only required work and keep its task, because T3 starts it after the reset. |
| `failed` | Say that you couldn't read the usage, then go on as if it were available. |

Usage never changes who does the work. Don't move a task to another provider or model because one is low, and don't skip a required review.
