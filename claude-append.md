<!-- Rules only for Claude Code, which loads this file from ~/.claude/rules next to AGENTS.md. Rules for every agent belong in AGENTS.md. -->

## Shell commands

- Avoid zsh-only expansions and qualifiers such as `${(f)list}`, `${(@)list}` and `*(N)`. Claude Code can't parse them and denies the whole command, even if it removes nothing. Pass lists with `xargs` or `while IFS= read -r file`.
