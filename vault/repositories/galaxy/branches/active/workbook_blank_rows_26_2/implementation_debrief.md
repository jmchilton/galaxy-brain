# Implementation debrief

**STATUS: READY.** Implements [workbook_blank_rows](../../../../../projects/galaxy_field_guides/blockers/workbook_blank_rows.md) on `release_26.2`. Head `d19f6b3acf9`, two commits (baseline tests, then the fix), pushed to `jmchilton`. Re-scoped once and hardened twice. No GitHub issue and no PR. (This line first attributed that to John's instruction; it came from the coordinating agent, gx_workhorse, not from John.)

## What it does

Both workbook parsers read their rows through one `read_data_rows` in `workbook_util.py`.

- A blank row is skipped wherever it is. The parsers used to stop at the first one and drop everything after it.
- A row with an identifier but no link raises an error naming the rows, e.g. `Rows 3 and 7 have values but nothing in the "URI" column.` At most ten row numbers are listed.
- An empty line in a text sample sheet used to raise `IndexError`. It is now a blank row.
- A line of only spaces in a text workbook used to fail delimiter detection. It is now a blank row.
- `0` and `False` are values. `None` and whitespace are empty.

## Decisions for John

- **Private openpyxl attribute.** The Excel reader's new `iter_numbered_rows` reads `Worksheet._cells` to yield only the rows holding a value. Without it, reading past the first blank row walks every row up to the last formatted cell and creates a cell for each position. No public API avoids that on a normally loaded workbook. The fallback is the [original scope alt](alts/original_scope.md), which keeps the readers untouched and stops after 1000 surplus blank rows.
- **Rows holding only added metadata are skipped silently.** Only identifying columns decide whether a row holds data: URI, FTP path, identifiers and collection name for fetch, plus the name outside collections; a sample sheet's own columns. A generated workbook's instructions sit under the second added column, and counting them turned leftover instruction text into errors. A parse log entry for these rows is a follow-up; it would conflict with the sibling branch today.
- **Text below the data in the link column is now a row.** A note typed in column A under a blank row used to be ignored and now reaches the rule builder preview.
- **`ExcelReadOnlyWorkbook.iter_rows` has no caller left in `lib`.** It stays as the protocol method behind the default `iter_numbered_rows`. Removing it was held back for the sibling merge.
- **Older releases.** The same loops are on 25.1, 26.0 and 26.1. A backport would be a separate branch, since 26.2 rewrote the call sites.

## Sibling branch `workbook_numeric_cells_26_2`

Same base commit, `fe84c387a65`. This branch owns which rows are read; the sibling converts values afterwards. Its parked head `09f871346b2` and this head merge with no conflicts in either order, and the merged tree passes 212 unit tests. Either can land first.

## Validation

- `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/`: 162 passed.
- The baseline commit's tests pass against the base `lib`. The fix commit's 20 other tests fail there.
- Old and new Excel row output compared across the ten fixture workbooks and 300 generated sheets: no difference up to the last valued row.
- `make format` clean. `mypy` on the three changed modules matches the base.
- Not run: API and Selenium tests. Their fixtures have no blank or incomplete rows. CI has not been seen.

## Hardening

- [Test challenges](test_challenges_debrief.md): two tests added, mutation-checked.
- [Codex review](codex_review.md): one finding acted on (spaces-only lines). Codex cannot run git or tests in its sandbox here, so it reviewed a pasted diff.
- [Code quality review](thermo_nuclear_review.md): one small edit.
- [Baseline refactor](baseline_refactor.md): none warranted.
- [Scope evaluation](scope_evaluation.md): keep the scope. The first one led to the [re-scope](implementation_rescope_debrief.md).
- Round 1: [earlier_drafts/1/](earlier_drafts/1/).

Two normal subagent reviews ran, on the first implementation and on the re-scope. Their main findings were fixed on the branch; John has the details.

## Follow-ups

- Parse log entry for skipped metadata-only rows, and showing the parse log in the client.
- Instructions on their own sheet in generated workbooks. Today a data row beside them picks up instruction text in added columns.
- `IDENTIFYING_COLUMN_TYPES` in the rule target vocabulary.
- Readers that take the mapped column indexes instead of a column count.
- The [workbook import guide outline](../../../../../projects/galaxy_field_guides/guides/workbook-import/OUTLINE.md) lists the silent stop as a likely mistake; that goes stale once this lands.

## Snapshot

```
created .../differential-review/snapshots/20261223T193807Z-hardening-d19f6b3acf95.json
  hardening @ d19f6b3acf95 vs origin/release_26.2 (merge-base fe84c387a65a)
  since 20261223T184100Z-implementation-a0b57e9ed279:
    commits: 0 same, 0 rebased, 1 changed, 1 new, 2 dropped
    hunks:   7 carried, 5 changed, 5 new, 2 dropped
    changed ea353db73883 Baseline tests for workbook rows beside instructions and trailing blank rows (3 differing hunks)
    new     d19f6b3acf95 Skip blank workbook rows and reject rows missing their first column
```
