# Initial implementation debrief

_This describes the first version. The [implementation debrief](implementation_debrief.md) describes the branch as it is now._

With "Optional Paired-end Indicator", the rule builder makes a forward file without a partner `unpaired`. It names samples with only a reverse file, or with an unpaired file next to a paired one, and keeps its button disabled until they are filtered out. Lists can be built from history datasets too. Client only.

## Commits

| Commit | What it does |
| --- | --- |
| Baseline tests | Pins down complete pairs and unknown indicators |
| Read the pair indicators in one place | Moves reading an indicator to `RuleBuilder/pairedFiles.ts` |
| Disable the button when a rule fails | The button stayed enabled after some failed rules, because their errors were read before the rules were applied |
| Keep the list of problems visible | Once closed, it stayed hidden, also for new problems |
| Keep files without a partner | The fix, with two browser tests |

## Choices

- **Files are matched in the table, before the request is built.** The old step looked for them in the finished request, which has another form for links than for datasets. Matching rows is the same for both, at any depth, and also without a list.
- **The check runs before the click.** In a wizard, an error after the click leaves only its message, without a way back.
- **Apply Rules isn't checked.** Its files are paired on the server, and its table is only a preview.
- **Unknown or repeated indicators** still give their own errors after the click.

## Checks

14 component tests and two Selenium tests pass, with CI's strict check for datasets without a history.

## Review

The [review](subagents/implementation_review.md) found that failed rules could leave the button enabled. Fixed.

```
created vault/repositories/galaxy/branches/active/optional_pair_lone_files_25_1/differential-review/snapshots/20270101T205758Z-implementation-483b385b4473.json
  implementation @ 483b385b4473 vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  first snapshot: 5 commits, 8 files, 18 hunks
```
