---
name: language-convention-check
description: Use ONLY when the user asks for a language convention check.
disable-model-invocation: true
---

# Language convention check

Check every line of code in scope against the conventions written in the applicable language skills, and nothing else. This is not a general code review. Report bugs, security, architecture, performance, test gaps, or style preferences only when a language skill defines them as conventions.

## Rules

- Read only. Use read-only inspection tools and non-mutating version-control commands, and never modify files or generated artifacts, including through formatters or generators. Report findings and convention problems instead of fixing them.
- A confirmed violation needs an explicit convention from an applicable language skill. Repository instructions can set scope and process, but they aren't conventions unless the language skill incorporates them.
- When code patterns disagree and no convention settles it, show the patterns and report the undefined preference instead of picking one.
- When conventions contradict each other, within one skill or across applicable skills for the same code, report the contradiction without choosing a side.
- When an in-scope language has no skill, say it has no convention source and don't invent one.

## Method

1. Use the user's exact scope.
2. Inventory the authored code files and languages in scope, excluding vendored dependencies, generated code, build output, caches, and other non-authored code unless the user includes them.
3. Load every applicable language skill and extract its explicit, checkable conventions.
4. Check every in-scope line against every applicable convention, reading structural context where a convention concerns files, types, modules, or project organization.

## Output

Return one numbered list, with each finding, convention problem, and the coverage summary as its own item, in this order:

1. Confirmed violations grouped by language and convention, each with the file and line, the violated convention, and a short explanation of the mismatch.
2. Contradictions in the convention sources.
3. Missing language skills and undefined preferences.
4. The selected scope and coverage, with the number of authored code files checked and any exclusions.
