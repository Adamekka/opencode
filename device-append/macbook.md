<!-- Rules only for the MacBook. link-config adds them to every agent's global instructions on that device. Rules for every device belong in AGENTS.md. -->

# This device: MacBook

## Devices

| Device | T3 environment | Hardware | Good for | Not for |
| --- | --- | --- | --- | --- |
| MacBook (this one) | the current one | Apple M5 Pro, 18 cores, 24 GB | Everything by default. Only this device has Xcode, simulators, signing, Mac apps and Gemini | |
| NixOS PC | `nixos` | Ryzen 7 7800X3D, 16 threads, 32 GB, Radeon RX 9070 with 16 GB, x86-64 Linux | Claude and GPT reviews, audits and research on pushed commits, Linux and Nix builds, local models | Apple platforms, Gemini, unpushed work |

## Moving work to the NixOS PC

- Before a long build or test suite, or several subagents at once, read the load of both devices with `t3_environment_read`. `t3_environment_links` gives the PC's `environmentId`.
- The MacBook is under load when `cpuUsedPercent` is 80 or more, or any `pressure` isn't `none`. Then start the work that the table allows on the PC, with `delegate_task` and `target.environmentId`. Use the model and options the work would get here. This comes before the rule to do your own row's work yourself.
- The PC is also the user's gaming desktop. When it's under load by the same measure, leave it alone and follow the `Machine load` rules here.
- Prefer work that ends in a report, such as tests, reviews and research. Write code on the MacBook, except in projects that live on the PC, such as its NixOS configuration.
- The PC sees only pushed commits. Never push just to move work there. Name the exact commit and have the task check it out in its own worktree, because the checkout there may hold the user's changes.
- Repositories have the same `~/Coding/<name>` path on both devices. Clone a missing one with `t3_project_clone` and register it with `t3_project_create`.
- When the PC isn't reachable, it's switched off. Do the work here and say so in one line. Never wait for it.
