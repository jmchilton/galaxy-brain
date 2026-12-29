# Re-scope debrief

The first [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended a modest expansion with two additions. One was taken, in a different form than proposed. The other was declined for this branch. The original scope is kept as an [alt](alts/original_scope.md) at `39580f6766b`.

## Taken: no cutoff, the Excel reader skips empty rows

The original scope kept a far-flung sheet cheap by stopping once blank rows outnumbered the others by more than 1000. That dropped any sample below such a gap without a message.

The cutoff is gone. The workbook readers gained `iter_numbered_rows`, which yields each row with its row number. For Excel it yields only the rows holding a value, read from the cells the worksheet already has. `read_data_rows` uses it, so every row with data is read and empty stretches cost nothing.

The evaluation proposed rewriting `ExcelReadOnlyWorkbook.iter_rows` to end at the last valued row. A first version did that. The review of it found the loop still did work for every row number up to the last value. `iter_rows` is now untouched, and has no caller left in `lib`.

**For John:** the Excel reader uses openpyxl's private `Worksheet._cells`. Nothing public reads a normally loaded worksheet without creating cells. Galaxy pins `openpyxl==3.1.5`; `pyproject.toml` allows later versions. A rename would fail the xlsx parse tests. The alt is the fallback.

## Declined: a parse log entry for skipped metadata-only rows

A row holding only added metadata, such as a genome with no link or identifier, is still skipped without a message. Reporting it in the parse log means editing the lines right after the `_load_row_data` calls in `parse()`, `parse_workbook()` and `parse_workbook_for_collection()`. The sibling branch changes those same lines, so the two would conflict in three places. It also needs the client schema regenerated, and nothing in the client shows the parse log. It is a follow-up for after both branches land.

## Also changed during the re-scope

- A dataset's name is an identifying column only when the fetch workbook is not for a collection. In a collection workbook it is added metadata and can sit over the instructions (Codex, round 1).
- A line of only spaces in a text workbook failed delimiter detection, on the base too. `_sniff_sample` now leaves blank lines out (Codex, round 2).
- `read_data_rows` checks the required cell first, which removes a precondition between two of its arguments (code quality review, round 2).

## Reviews

A normal subagent review ran on the first re-scoped version, `bbb2e889c9f`. Its main finding led to `iter_numbered_rows`; John has the details. It also compared the old and new Excel row output across the ten fixture workbooks and 300 generated sheets and found no difference up to the last valued row.

The second [scope evaluation](scope_evaluation.md) recommends keeping the scope.

## Coordination with `workbook_numeric_cells_26_2`

The sibling agreed to the reader change before it was made. Its parked head `09f871346b2` merges into `d19f6b3acf9` with no conflicts, and the combined tests pass (212). Import blocks in the two shared test files were the only place the branches collided along the way; this branch now adds no name to them beyond `Workbook`, `workbook_to_bytes` and a `workbook_util` module import.
