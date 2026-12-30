# This device: MacBook

## Devices

| Device | T3 environment | Hardware | Work |
| --- | --- | --- | --- |
| MacBook (this one) | the current one | Apple M5 Pro, 18 cores, 24 GB | Everything that needs macOS: Xcode, simulators, signing, Mac apps |
| NixOS PC | `nixos` | Ryzen 7 7800X3D, 16 threads, 32 GB, Radeon RX 9070 with 16 GB, x86-64 Linux, Docker | Everything else: servers, websites, tools, Linux builds and tests, audits, research, local models |

## Where work runs

- Work that doesn't need macOS runs on the NixOS PC, no matter how busy the MacBook is. That includes writing the code. For a few quick commands, stay here.
- Before you send work there, check first that the PC answers (`t3_environment_links`, which also gives its `environmentId`), then its load (`t3_environment_read`).
- **When the PC isn't available, do the work here** and say so in one line. Never wait for it. It isn't available when it doesn't answer, because it's switched off then, or when `cpuUsedPercent` is 80 or more or any `pressure` isn't `none`, because it's also the user's gaming desktop.
- Reviews and second opinions run on the device where the code is, so nothing has to be pushed for them.
- Ways to run work there:
  - Start new threads there: `t3_thread_launch` with the PC's `environmentId`. That's the best way, because it never asks the user anything.
  - A thread that already runs here changes its machine with `t3_thread_handoff`, which takes the code and uncommitted edits along. It shows the user a card that they must accept, so do it once, before the work starts. Put the remaining work into `continuationPrompt`.
  - Subagents of a thread that must stay here: `delegate_task` with `target.environmentId`. This comes before the rule to do your own row's work yourself. A subagent that needs unpushed work runs here.
- Never build your own way to copy code between the devices.
- The PC has only pushed commits. In new threads and subagent tasks, name the exact commit and have the work done in its own worktree, because the checkout there may hold the user's changes. Never push just to move work there. A moved thread brings its code along and needs neither.
- Updating `~/.config/opencode` there after a push, as the `agent-instructions` skill says, is an exception: it happens in the checkout itself instead of a worktree, and also while the PC is busy, because it takes seconds.
- Agents on the PC don't see this file. Put these rules into every `continuationPrompt`, first message and task:
  - Heavy commands run with low priority, such as `nice -n 19` and `docker run --cpu-shares 128`, so a game stays smooth.
  - Pushing a RiviaCorp server runs its complete tests, so do server work on the PC from the start and push it there. Push a server from the MacBook only while the PC isn't available. To run them without a push, these scripts test one commit in Docker, with the databases in memory, because the PC's disk is too slow for them: `~/.cache/swift-linux-tests/swift-linux-test <BackendUtils|AppPlatform> <commit>` and `~/.cache/aso-tool-tests/aso-tool-test <commit> <test|test:integration>`.
- Repositories have the same `~/Coding/<name>` path on both devices. Clone a missing one with `t3_project_clone` and register it with `t3_project_create`.
