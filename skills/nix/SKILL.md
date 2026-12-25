---
name: nix
description: When editing Nix files.
---

# Nix

## Formatting and linting

- Format each file in place with `nixfmt FILE`.
- Check each file's formatting without modifying it with `nixfmt --check FILE`.

## Failures

- Check option values and combinations with `assertions` so a bad NixOS configuration fails at evaluation, before anything is built or activated.
- Give every systemd service or timer that runs unattended an `onFailure` unit that alerts the user.

## Sorting

- Alphabetically sort attribute names, option names, imports, package lists, module lists, overlays, environment variables, formatter/linter configuration, and any other sortable structure without changing behavior. Apply this to nested structures too.
- Preserve semantic order when changing it would alter behavior, such as ordered shell commands, firewall rules, overlays with dependency order, or lists where earlier entries intentionally override later entries.
- When semantic order prevents alphabetical sorting, keep the existing order and mention the reason before handing off.
