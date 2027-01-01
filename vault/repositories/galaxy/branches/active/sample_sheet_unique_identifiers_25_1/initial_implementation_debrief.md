# Initial implementation debrief

**Earlier state:** this describes the first implementation, before its review and the hardening. The [implementation debrief](implementation_debrief.md) has the current one. The review changed three things:

- A `Name` column in an uploaded sheet is ignored now. It replaced the identifiers, so samples were still lost.
- Pairs pasted in two columns are named after the words that both file names start with, and no longer by `guessNameForPair`.
- Queries such as `?download=1` are no longer part of a name.

Every row of a sample sheet gets its own identifier, and a sheet with missing or repeated identifiers isn't sent. Base `release_25.1` at `41ee2dc2dd0`, head `2f1ebbe3635`, 5 commits, client only.

| Commit | What it does |
| --- | --- |
| Baseline tests | Pins down the names that Galaxy gives today |
| Fill the sample sheet grid with the pairs (from 26.1, #25247) | Without it, pairs pasted in two columns never reach the sheet on 25.1, so naming them would do nothing |
| Give each row its own identifier | `quant`, `quant_2`, for single files, automatic pairs and left over files. Names pairs pasted in two columns |
| Don't import missing or repeated identifiers | A message when **Import** is clicked. The cell's own check for repeated names works now |
| Browser tests | Two imports, with the stored files checked |

## Choices

- **Names and check are in a new file,** `sheet/identifiers.ts`. The sheet was rewritten in 26.2, so it only gets one call.
- **Identifiers that come with the links are never changed,** only refused if they repeat. An empty cell in such a table gets a name from the file.
- **Pairs pasted in two columns** are named by `guessNameForPair` without the `_1` and `_2` filters, which would turn `sample_12_1.fq` into `sample`. Automatic pairs have that problem today. It isn't fixed here.
- **The message is a toast,** like the one for missing links in `fetch_import_failures_26_2`.

## Checks

13 component tests and 2 Selenium tests pass, with CI's strict check. `vue-tsc`, ESLint, prettier, black and ruff pass.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/sample_sheet_unique_identifiers_25_1/differential-review/snapshots/20270101T171645Z-implementation-2f1ebbe36355.json
  implementation @ 2f1ebbe36355 vs origin/release_25.1 (merge-base 41ee2dc2dd02)
  first snapshot: 5 commits, 8 files, 17 hunks
```
