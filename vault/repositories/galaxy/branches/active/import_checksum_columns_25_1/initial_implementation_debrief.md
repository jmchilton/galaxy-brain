# Initial implementation debrief

Checksum columns of import sheets work in rule-based import, and a paired sample sheet uses its second checksum column. Base `release_25.1` at `a8120bf2f91`, head `9b76f930aa9`, 5 commits.

| Commit | What it does |
| --- | --- |
| Baseline tests for the checksum columns of import sheets | Pins down the requests for MD5 columns |
| Send SHA checksum columns of the rule builder to the API | Right names, in a typed table that the compiler checks against the API and the column types |
| Don't check files against blank checksum cells in the rule builder | A blank cell is left out of the request |
| Use the second checksum column of a paired sample sheet | Each column shows and sends its own cells |
| Refuse one checksum for two files in rule-based import | Changes behavior. Nothing depends on it, so it can be dropped |

## Choices

- **The refusal looks at the rows, not only the headers.** The proposal would refuse any sheet with two links and one checksum column. The branch refuses it only if a row has both links and a checksum. So blank checksum cells pass, and so do optional second links that are all empty.
- **Checksums are trimmed**, like links are.
- **SHA columns of sample sheets stay unchecked** in 25.1 to 26.2, as the proposal says. The server ignores the keys they send.

The [review](subagents/implementation_review.md) led to six changes. Tests: 10 client tests, 20 Python tests, `vue-tsc`, ESLint, prettier, black, isort, ruff and mypy pass.

```
created /home/ubuntu/projects/repositories/galaxy-brain/vault/repositories/galaxy/branches/active/import_checksum_columns_25_1/differential-review/snapshots/20270101T133701Z-implementation-9b76f930aa96.json
  implementation @ 9b76f930aa96 vs origin/release_25.1 (merge-base a8120bf2f917)
  first snapshot: 5 commits, 8 files, 15 hunks
```
