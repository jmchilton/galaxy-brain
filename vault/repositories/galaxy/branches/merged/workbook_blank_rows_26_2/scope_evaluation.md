Run via claude-fable-5-2 at low effort.

**Recommendation: keep the scope as implemented.** This is the second evaluation, after the re-scope. The branch at `b46628bcb25` meets every aim in the plan for both parsers, and the silent loss of data below a long gap, which the first evaluation expanded the scope for, is gone. One silent skip remains: a row holding only added metadata. Reporting it is the only expansion I would otherwise recommend, and it is better done after the sibling branch lands, because it edits the three lines the sibling changes and nothing in the client shows the parse log yet. Nothing here is worth stopping the branch for. One point is for John to confirm at review and is not a scope change: the Excel reader uses openpyxl's private `Worksheet._cells`. The rest are follow-ups, listed below.

## Possible Decompositions

The diff `fe84c387a65..b46628bcb25` is 147 added and 19 removed lines in three `lib` files, plus 273 added lines of tests, in three commits. The third commit (`wip round 2 test challenge and sniff fix`) is not in final form. These are ways the branch could split; none is recommended here.

**One PR.** Baseline tests first, then the fix with the round 2 commit folded in.

**Baseline tests, then the fix.**

1. `b0941bc8e93` alone: tests for rows beside the instructions and for trailing blank rows. No `lib` change, passes on the base.
2. Everything else.

**Sniff fix on its own.** The `_sniff_sample` change (a line of only spaces no longer fails delimiter detection) is a separate pre-existing bug in the text reader with its own test. It depends on nothing else on the branch and could land first or in parallel.

**Reader, then rules.**

1. Baseline tests.
2. `iter_numbered_rows` on `ReadOnlyWorkbook` and `ExcelReadOnlyWorkbook`, with its direct test. It has no caller until step 3, so it is hard to review alone.
3. `read_data_rows`, `_is_empty_cell`, `_is_blank_row`, `_incomplete_rows_message`, both `_load_row_data` call sites, `IDENTIFYING_COLUMN_TYPES` and the parser tests.

**By parser.**

1. Baseline tests.
2. The reader, `read_data_rows` and the fetch call site with `IDENTIFYING_COLUMN_TYPES` and the fetch tests. This is the bug the plan reproduced.
3. The sample sheet call site and its tests, including the collection path. It depends on 2 for the helper.

## Follow-ups

These are recorded so they are not lost. None is recommended for this branch.

- Parse-log entry for skipped metadata-only rows (scope 3), after both workbook branches land.
- Show the parse log in the upload wizards (scope 8), on `dev`.
- Move instructions to their own sheet in generated workbooks (scope 5), on `dev`. This also fixes data rows picking up instruction text (scope 6).
- Declare identifying target types in the rule target vocabulary (scope 7), on `dev`.
- Read only the mapped columns instead of a column count (scope 9).
- A backport branch for 25.1-26.1 (scope 10), if John wants one.

## Scopes considered

### 1. As implemented (recommended)

Both parsers read rows through one `read_data_rows`. A row with no identifying cell is skipped wherever it is, and a row with an identifying value but no first URI or first column raises one error naming the rows. The Excel reader yields only rows that hold a value, so there is no cutoff, and a line of only spaces in a text workbook no longer breaks delimiter detection.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all three aims in the plan and both of its "watch for" items</li><li>No data row with a link or identifier is dropped silently any more, at any depth</li><li>One definition of blank and incomplete for both parsers</li><li>Also fixes two pre-existing text workbook failures: `IndexError` on an empty line, and delimiter detection on a line of spaces</li><li>Stays inside the row loop, so the sibling merges with no conflicts</li></ul> | <ul><li>A row holding only added metadata is still skipped without a message</li><li>Reads openpyxl's private `Worksheet._cells`; `pyproject.toml` allows any openpyxl from 3.1.5 up</li><li>`ExcelReadOnlyWorkbook.iter_rows` no longer has a caller in `lib`</li></ul> |

<details>
<summary>Details: the private attribute and the unused method</summary>

- `_cells` is the dict openpyxl's own `iter_rows`, `max_row` and `cell()` are built on, and it has been stable across the 3.x series. Galaxy pins `openpyxl==3.1.5` for its own deployments, but the package requirement is `>=3.1.5`. The risk is a future openpyxl release, not today's. The alt branch `workbook_blank_rows_26_2_alt_original_scope` keeps the version with no private access and a 1000-blank-row cutoff. This is a choice between two implementations of the same scope, so it does not need the branch parked.
- `ExcelReadOnlyWorkbook.iter_rows` is still required by the `ReadOnlyWorkbook` protocol and is the fallback the default `iter_numbered_rows` uses, so it is not dead by design. A reviewer may ask for it to be removed or for the protocol to be reduced to one method. That is a cleanup inside the current scope.

</details>

### 2. Guard or replace the private `_cells` access

Keep the same behavior but reach it without a private attribute: load in read-only mode, or fall back to `iter_rows` when `_cells` is missing.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the one thing a reviewer is most likely to question</li><li>A fallback keeps parsing correct if openpyxl ever renames the attribute</li></ul> | <ul><li>Read-only mode makes `read_column_header_titles` slow (`worksheet.cell` per header) and that function is the sibling's</li><li>A fallback is a second code path that no test can reach on the pinned version</li><li>The first evaluation measured the public walk at 15 s and 450 MB for one formatted cell at the last row</li></ul> |

Not recommended. If John does not want the private attribute, the alt branch is the answer, not a third variant.

### 3. Record skipped metadata-only rows in the parse log

`read_data_rows` also returns the numbers of skipped rows that had a value in a non-identifying column, and the three parse functions add one parse log entry listing them. The first evaluation recommended this and it was declined.

| Pros | Cons |
| --- | --- |
| <ul><li>Closes the last silent skip; a row with a genome and no link is "other values but no link" in the plan's words</li><li>Keeps the tolerance for instruction text</li></ul> | <ul><li>Edits the line after each `_load_row_data` call in `parse()`, `parse_workbook()` and `parse_workbook_for_collection()`, which the sibling changes: three certain merge conflicts</li><li>Adds a log entry model to two response schemas, so the client schema is regenerated</li><li>The client shows the parse log nowhere, so a wizard user sees no difference</li><li>A generated workbook with two added columns would always log its instruction rows</li></ul> |

Not recommended now. The reasons for declining hold: the cost is paid on this branch and the benefit only arrives with a client change. It is the first follow-up once both branches land.

### 4. Reject metadata-only rows by recognising Galaxy's instruction cells

Match the cells under added columns against the text Galaxy writes and treat any other metadata-only row as an error.

| Pros | Cons |
| --- | --- |
| <ul><li>A row with only a genome becomes an error, as the plan first suggested</li></ul> | <ul><li>Instruction lines are wrapped free text; matching them means keeping every string of every release</li><li>Breaks on templates downloaded from another Galaxy version</li><li>Turns a tolerated layout into a new source of errors on a release branch</li></ul> |

Not recommended, as in the first evaluation.

### 5. Move instructions to their own sheet in generated workbooks

Generated workbooks put the instructions on a second sheet, so nothing sits beside the data.

| Pros | Cons |
| --- | --- |
| <ul><li>Removes the cause of the silent skip and of scope 6 at the source</li><li>The parser could later treat every column alike</li></ul> | <ul><li>Changes what users see in every template; screenshots, the field guide and Selenium tests follow</li><li>Workbooks already downloaded keep the old layout, so the parser tolerance stays regardless</li><li>It is generation code, which the sibling is editing for Text formatting</li></ul> |

A follow-up on `dev`.

### 6. Stop data rows picking up instruction text in added columns

Pre-existing: a data row at row 3 or below, in a workbook with two or more added columns, gets `> 1.` or an instruction line as its value in those columns.

| Pros | Cons |
| --- | --- |
| <ul><li>Wrong values reach the rule builder today with no message</li><li>The branch's baseline tests already pin this layout</li></ul> | <ul><li>Fixing it on parse needs the recognition of scope 4, with the same fragility</li><li>Fixing it at the source is scope 5</li><li>It decides cell values, not which rows are read, so it is on the sibling's side of the agreed split</li></ul> |

Not recommended here. Scope 5 fixes it.

### 7. Move `IDENTIFYING_COLUMN_TYPES` into the rule target vocabulary

Declare which target types identify a dataset in `rule_target_models.py` or `rule_targets.yml` instead of a set in the fetch module.

| Pros | Cons |
| --- | --- |
| <ul><li>A new target type would have to say which kind it is</li><li>The right home for the fact</li></ul> | <ul><li>As a YAML attribute it changes the API schema</li><li>`name` identifies only outside collections, so it is not a plain flag; the re-scope made this more visible</li><li>A plain move edits an import block the sibling also edits</li><li>No behavior change for users</li></ul> |

A follow-up on `dev` after both branches land.

### 8. Show the parse log in the client

Show parse log entries in the upload wizards.

| Pros | Cons |
| --- | --- |
| <ul><li>Makes scope 3 worth doing</li><li>The log already carries entries nobody sees (inferred columns, delimiter)</li></ul> | <ul><li>The incomplete-row error needs nothing: both wizards already show a failed parse's message</li><li>A new UI element in two wizards, with tests and screenshots</li></ul> |

A client feature for `dev`.

### 9. Read only the mapped columns

The readers take the mapped column indexes instead of a column count, so a sheet with a recognised header far to the right does not build full-width rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Cost would follow the number of mapped columns, not the sheet width</li><li>It is a change to the reader this branch now owns</li></ul> | <ul><li>Pre-existing, and already much cheaper than the base: the Excel reader builds a tuple only for rows that hold a value</li><li>Changes the row shape both `_load_row_data` loops and the sibling's conversion index into</li><li>No user has a sheet like this in any report or fixture</li></ul> |

Not recommended. The row shape is the contract between the two branches.

### 10. Port the fix to 25.1-26.1

Both `break` loops are on `release_25.1`, `release_26.0` and `release_26.1`.

| Pros | Cons |
| --- | --- |
| <ul><li>Silent data loss is serious, which pushes toward an older release</li><li>`workbook_util.py` additions are self-contained; only the call sites need hand-porting</li></ul> | <ul><li>Rebasing onto an older base conflicts on merge-forward, since 26.2 rewrote the loops, and breaks the base agreed with the sibling</li><li>Adds a new error to point releases</li><li>25.1 is at or near the one-year support line</li></ul> |

Not a change to this branch. A separate backport branch after this one lands, if John wants it.

### 11. Contract to the alt: public API and a blank-row cutoff

The branch as it stood before the re-scope, kept as `workbook_blank_rows_26_2_alt_original_scope`.

| Pros | Cons |
| --- | --- |
| <ul><li>No private openpyxl attribute</li><li>Workbook readers untouched</li></ul> | <ul><li>Data more than 1000 blank rows below the rest is dropped with no message, in both Excel and text workbooks</li><li>The plan's aim is that nothing is dropped silently</li></ul> |

Not recommended. It exists so John can pick it without more work.

### 12. Contract to skipping blank rows only

Drop the incomplete-row error; only skip blank rows.

| Pros | Cons |
| --- | --- |
| <ul><li>Smallest diff, no new error</li></ul> | <ul><li>The plan's fourth reproduction (identifier, no link) would still lose the row silently</li></ul> |

Not recommended.
