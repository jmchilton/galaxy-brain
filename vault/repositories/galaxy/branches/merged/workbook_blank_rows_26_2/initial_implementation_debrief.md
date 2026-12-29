# Initial implementation debrief

Implements [workbook_blank_rows](../../../../../projects/galaxy_field_guides/blockers/workbook_blank_rows.md) on `release_26.2`. Head `a0b57e9ed27`, three commits, pushed to `jmchilton`.

## What changed

Both `_load_row_data` loops now read their rows through a new `read_data_rows` in `workbook_util.py`.

- A row with no identifying column filled in is blank and skipped, wherever it is.
- A row with an identifying value but nothing in the first URI column (fetch) or first column (sample sheets) raises `RequestParameterInvalidException`. All such rows are reported together, e.g. `Rows 3 and 7 have values but nothing in the "URI" column.` The list is capped at ten row numbers.
- An empty cell is `None` or whitespace. `0` and `False` are values.
- An empty line in a text sample sheet used to raise `IndexError`. It is now a blank row.

## Decisions

- **Identifying columns decide blankness.** For fetch these are the URI, FTP path, name, identifier and collection name columns. For sample sheets they are the sheet's own columns. Added metadata columns are read but don't make a row on their own. A generated workbook's instructions sit under the second added column, and the first version of the fix turned those leftover cells into errors. The cost: a row holding only a genome or tag and no link is skipped without a message.
- **Reading stops long after the data.** Once blank rows outnumber the other rows by more than 1000, the rest of the sheet is not read. Without this, one formatted cell at the bottom of a sheet made the parse walk a million rows. Data after such a gap is not read, and nothing says so.
- **Text below the data in the URI column is now a row.** A note typed in column A under a blank row used to be ignored. It now shows up as a row in the rule builder preview.
- **Helper lives in `workbook_util.py`** so the two parsers can't drift apart again.

## Coordination with `workbook_numeric_cells_26_2`

Same base commit, `fe84c387a65`. This branch owns the row loops; the sibling converts values after they return. Its head `d2a0ce40053` merges into `a0b57e9ed27` with no conflicts, and the combined tests pass (195).

## Validation

- Unit tests: `test/unit/app/tools/test_fetch_workbooks.py` and `test/unit/data/dataset_collections/` pass (153).
- The baseline commit passes against the base `lib` (checked by the reviewer).
- Every fixture workbook under `app_unittest_utils` and `model/unittest_utils` parses as before.
- `ruff`, `black`, `isort` clean. `mypy` on the three changed modules matches the base.
- Not run: API and Selenium tests. They use fixtures with no blank or incomplete rows.

## Review

A normal subagent review ran on `e4d5f0d9e3f`. Its two substantive findings led to the third commit; John has the details.

## Snapshot

```
created .../differential-review/snapshots/20261223T184100Z-implementation-a0b57e9ed279.json
  implementation @ a0b57e9ed279 vs origin/release_26.2 (merge-base fe84c387a65a)
  first snapshot: 3 commits, 5 files, 14 hunks
```
