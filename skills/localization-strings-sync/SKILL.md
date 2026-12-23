---
name: localization-strings-sync
description: When Swift strings need to be localized.
---

# Localization strings sync

Run the bundled `scripts/genstrings.swift` and `scripts/syncstrings.swift` from this skill's directory, written below as `<skill-dir>`, instead of commands from PATH. They are executable Swift scripts; `genstrings` on PATH may be Apple's unrelated tool.

## Workflow

1. Identify the Swift source root to scan and the localization root that contains `en.lproj` plus sibling locale folders. Check the scope first because `syncstrings` processes every `en.lproj/*.strings` table under that root, including `InfoPlist.strings`.
2. Regenerate the English baseline with `<skill-dir>/scripts/genstrings.swift <source-root> > <localization-root>/en.lproj/Localizable.strings`. The script can print errors and still exit 0, so before the next step check its output for errors and the baseline's Git diff for unexpected removed keys. If extraction failed, restore the baseline with Git and report it.
3. Run `<skill-dir>/scripts/syncstrings.swift <localization-root> en` to give sibling locale files the English key set, removing whole entries only when their keys no longer exist in English.
4. Translate `TODO` placeholders left by `syncstrings`, matching each locale's existing terminology and tone. For Arabic, Hebrew, Urdu and other right-to-left locales, follow [Right-to-left translations](#right-to-left-translations).
5. Run `<skill-dir>/scripts/syncstrings.swift --check <localization-root> en`. Resolve any sync issues or remaining `TODO` translations and rerun until it passes.
6. Commit the localization changes in the Git repository containing the localized strings using [git-commit](../git-commit/SKILL.md). Use the exact subject `locale`, which overrides that skill's Conventional Commit subject format, and keep its `Author` model trailer. Include only localization changes from this sync.

## Right-to-left translations

Apple platforms lay a text out in the direction of its first letter, so one that starts with a Latin word shows its parts in the wrong order.

1. Write the translation in the language's natural word order. Never copy the English order: the mark from step 2 would make such a text read backwards.
2. Decide for each line whether it needs a right-to-left mark, written as `\U200F`, at the start:

| Line | Example | Mark |
| --- | --- | --- |
| Starts with a Latin word, followed by right-to-left words | `"\U200FPremium פעיל!"` | Yes |
| Starts with an inserted value in quotation marks or brackets, or after a number | `"\U200F«%@» حذف کریں؟"` | Yes |
| Has inserted text but no letters of its own | `"\U200F%@/%@"` | Yes |
| Starts with an inserted value, followed by right-to-left words | `"%@ בחיוב חודשי"` | Yes, unless the code uses `localizedFormat` |
| Contains only a Latin name | `"iCloud"` | No |

3. Mark numbers inside a line that would join the wrong neighbor:

| Number | Example | Mark before the number |
| --- | --- | --- |
| Temperature, which otherwise shows as "C° 20" | `"فوق \U200E20 °C"` | Left-to-right, `\U200E` |
| Belongs to the right-to-left words after it but follows a Latin word | `"\U200FTCP %d:\U200F %d مللي ثانية"` | Right-to-left, `\U200F` |

Always put the marks in the translation. A mark that code adds after formatting doesn't keep inserted names and prices in order. When code joins a name with other text, use a key such as `"%@ · %@".localizedFormat(name, date)` instead of `+` or `joined`, so the name can't turn the line around.

## Guardrails

- Do not manually add `TODO` placeholders or remove stale keys in target locales when `syncstrings` can do it.
- Do not change existing non-`TODO` target translations that still correspond to English keys; `syncstrings` preserves those raw values.
- Call out translations that need native-speaker review.
